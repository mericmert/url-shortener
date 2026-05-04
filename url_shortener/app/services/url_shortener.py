import re
import string
import threading

from sqlalchemy import delete, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.db import URL_HI_SEQUENCE
from app.core.models import UrlMapping

BASE62_ALPHABET = string.digits + string.ascii_letters
HI_LO_BLOCK_SIZE = 1000

# https://gist.github.com/gruber/8891611
URL_CORRECTNESS_REGEX = r"(?i)\b((?:https?:(?:/{1,3}|[a-z0-9%])|[a-z0-9.\-]+[.](?:com|net|org|edu|gov|mil|aero|asia|biz|cat|coop|info|int|jobs|mobi|museum|name|post|pro|tel|travel|xxx|ac|ad|ae|af|ag|ai|al|am|an|ao|aq|ar|as|at|au|aw|ax|az|ba|bb|bd|be|bf|bg|bh|bi|bj|bm|bn|bo|br|bs|bt|bv|bw|by|bz|ca|cc|cd|cf|cg|ch|ci|ck|cl|cm|cn|co|cr|cs|cu|cv|cx|cy|cz|dd|de|dj|dk|dm|do|dz|ec|ee|eg|eh|er|es|et|eu|fi|fj|fk|fm|fo|fr|ga|gb|gd|ge|gf|gg|gh|gi|gl|gm|gn|gp|gq|gr|gs|gt|gu|gw|gy|hk|hm|hn|hr|ht|hu|id|ie|il|im|in|io|iq|ir|is|it|je|jm|jo|jp|ke|kg|kh|ki|km|kn|kp|kr|kw|ky|kz|la|lb|lc|li|lk|lr|ls|lt|lu|lv|ly|ma|mc|md|me|mg|mh|mk|ml|mm|mn|mo|mp|mq|mr|ms|mt|mu|mv|mw|mx|my|mz|na|nc|ne|nf|ng|ni|nl|no|np|nr|nu|nz|om|pa|pe|pf|pg|ph|pk|pl|pm|pn|pr|ps|pt|pw|py|qa|re|ro|rs|ru|rw|sa|sb|sc|sd|se|sg|sh|si|sj|Ja|sk|sl|sm|sn|so|sr|ss|st|su|sv|sx|sy|sz|tc|td|tf|tg|th|tj|tk|tl|tm|tn|to|tp|tr|tt|tv|tw|tz|ua|ug|uk|us|uy|uz|va|vc|ve|vg|vi|vn|vu|wf|ws|ye|yt|yu|za|zm|zw)/)(?:[^\s()<>{}\[\]]+|\([^\s()]*?\([^\s()]+\)[^\s()]*?\)|\([^\s]+?\))+(?:\([^\s()]*?\([^\s()]+\)[^\s()]*?\)|\([^\s]+?\)|[^\s`!()\[\]{};:'\".,<>?«»""''])|(?:(?<!@)[a-z0-9]+(?:[.\-][a-z0-9]+)*[.](?:com|net|org|edu|gov|mil|aero|asia|biz|cat|coop|info|int|jobs|mobi|museum|name|post|pro|tel|travel|xxx|ac|ad|ae|af|ag|ai|al|am|an|ao|aq|ar|as|at|au|aw|ax|az|ba|bb|bd|be|bf|bg|bh|bi|bj|bm|bn|bo|br|bs|bt|bv|bw|by|bz|ca|cc|cd|cf|cg|ch|ci|ck|cl|cm|cn|co|cr|cs|cu|cv|cx|cy|cz|dd|de|dj|dk|dm|do|dz|ec|ee|eg|eh|er|es|et|eu|fi|fj|fk|fm|fo|fr|ga|gb|gd|ge|gf|gg|gh|gi|gl|gm|gn|gp|gq|gr|gs|gt|gu|gw|gy|hk|hm|hn|hr|ht|hu|id|ie|il|im|in|io|iq|ir|is|it|je|jm|jo|jp|ke|kg|kh|ki|km|kn|kp|kr|kw|ky|kz|la|lb|lc|li|lk|lr|ls|lt|lu|lv|ly|ma|mc|md|me|mg|mh|mk|ml|mm|mn|mo|mp|mq|mr|ms|mt|mu|mv|mw|mx|my|mz|na|nc|ne|nf|ng|ni|nl|no|np|nr|nu|nz|om|pa|pe|pf|pg|ph|pk|pl|pm|pn|pr|ps|pt|pw|py|qa|re|ro|rs|ru|rw|sa|sb|sc|sd|se|sg|sh|si|sj|Ja|sk|sl|sm|sn|so|sr|ss|st|su|sv|sx|sy|sz|tc|td|tf|tg|th|tj|tk|tl|tm|tn|to|tp|tr|tt|tv|tw|tz|ua|ug|uk|us|uy|uz|va|vc|ve|vg|vi|vn|vu|wf|ws|ye|yt|yu|za|zm|zw)\b/?(?!@)))"


class UrlShortenerService:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._next_id = 0
        self._max_id = -1

    @staticmethod
    def is_url_valid(long_code: str) -> bool:
        return re.match(URL_CORRECTNESS_REGEX, long_code) is not None

    def _generate_short_code(self, session: Session) -> str:
        numeric_id = self._next_numeric_id(session)
        return self._encode_base62(numeric_id)

    def _next_numeric_id(self, session: Session) -> int:
        with self._lock:
            if self._next_id <= self._max_id:
                value = self._next_id
                self._next_id += 1
                return value
        start, end = self._fetch_next_block(session)
        with self._lock:
            if self._next_id > self._max_id:
                self._next_id = start
                self._max_id = end
            value = self._next_id
            self._next_id += 1
            return value

    @staticmethod
    def _encode_base62(value: int) -> str:
        if value < 0:
            raise ValueError("Value must be non-negative")
        if value == 0:
            return BASE62_ALPHABET[0]
        base = len(BASE62_ALPHABET)
        chars: list[str] = []
        while value:
            value, remainder = divmod(value, base)
            chars.append(BASE62_ALPHABET[remainder])
        return "".join(reversed(chars))

    @staticmethod
    def _fetch_next_block(session: Session) -> tuple[int, int]:
        hi_value = session.execute(text(f"SELECT nextval('{URL_HI_SEQUENCE}')")).scalar_one()
        start = hi_value * HI_LO_BLOCK_SIZE
        end = start + HI_LO_BLOCK_SIZE - 1
        return start, end

    def get_or_create(self, session: Session, long_url: str, user: str) -> str:
        self._ensure_valid_url(long_url)

        existing = session.execute(
            select(UrlMapping.short_code).where(
                UrlMapping.long_url == long_url,
                UrlMapping.owner == user,
            )
        ).scalar_one_or_none()
        if existing:
            return existing

        return self._create_mapping(session, long_url, user)

    def update_url(self, session: Session, short_code: str, original_url: str, user: str) -> None:
        mapping = session.get(UrlMapping, short_code)
        if not mapping:
            raise LookupError
        if mapping.owner != user:
            raise PermissionError
        self._ensure_valid_url(original_url)
        mapping.long_url = original_url
        session.commit()

    def delete_url(self, session: Session, short_code: str, user: str) -> None:
        mapping = session.get(UrlMapping, short_code)
        if not mapping:
            raise LookupError
        if mapping.owner != user:
            raise PermissionError
        session.delete(mapping)
        session.commit()

    def clear_store(self, session: Session) -> None:
        session.execute(delete(UrlMapping))
        session.commit()

    def get_url(self, session: Session, short_code: str) -> str | None:
        mapping = session.get(UrlMapping, short_code)
        return mapping.long_url if mapping else None

    def get_all_urls(self, session: Session, user: str) -> dict[str, str]:
        mappings = session.execute(select(UrlMapping).where(UrlMapping.owner == user)).scalars().all()
        return {mapping.short_code: mapping.long_url for mapping in mappings}

    def _create_mapping(self, session: Session, long_url: str, user: str) -> str:
        while True:
            short_code = self._generate_short_code(session)
            session.add(UrlMapping(short_code=short_code, long_url=long_url, owner=user))
            try:
                session.commit()
                return short_code
            except IntegrityError:
                session.rollback()

    @staticmethod
    def _ensure_valid_url(url: str) -> None:
        if not UrlShortenerService.is_url_valid(url):
            raise ValueError("Invalid URL provided")
