import asyncio
import random
import logging
from app.utils import send_via_waha
from app.database import save_message
from app.config import (
    LONG_PAUSE_PROBABILITY,
    LONG_PAUSE_MIN_SECONDS,
    LONG_PAUSE_MAX_SECONDS,
)

logger = logging.getLogger(__name__)


def random_delay(message_text: str) -> int:
    word_count = len(message_text.split())

    if word_count <= 5:
        delay = random.randint(2, 4)
    elif word_count <= 15:
        delay = random.randint(4, 7)
    else:
        delay = random.randint(7, 10)

    # Occasionally simulate getting distracted
    if random.random() < LONG_PAUSE_PROBABILITY:
        delay += random.randint(LONG_PAUSE_MIN_SECONDS, LONG_PAUSE_MAX_SECONDS)

    return delay


async def schedule_delayed_send(contact_id: int, wa_number: str, text: str, delay_seconds: int):
    logger.info("Scheduled send to %s in %ds: %s", wa_number, delay_seconds, text[:50])
    await asyncio.sleep(delay_seconds)
    success = await send_via_waha(wa_number, text)
    if success:
        await save_message(contact_id, "assistant", text)
        logger.info("Sent reply to %s", wa_number)
    else:
        logger.error("Failed to send reply to %s", wa_number)