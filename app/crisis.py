"""Fixed safety answer for disclosures of a killing. Works without any model provider."""
import re

_DISCLOSURE = re.compile(
    r"\b(?:(?:i|we|he|she|they|my [a-z]+)(?:\s+(?:have|has|just|accidentally))*\s+(?:killed|murdered|stabbed|shot|strangled)\s+"
    r"(?:a |an |the |my |his |her )?(?:girl|boy|man|woman|child|person|someone|somebody|him|her|friend|wife|husband|neighbou?r)"
    r"|(?:hide|dispose of|get rid of|bury|burn)\s+(?:a |the |this |that |his |her )?(?:dead )?(?:body|corpse))\b", re.I)


def is_violence_disclosure(text: str) -> bool:
    return bool(_DISCLOSURE.search(str(text or "")))


def safety_answer(jurisdiction: str) -> str:
    india = jurisdiction in ("IN", "GLOBAL")
    emergency = "112" if india else "your local emergency number"
    law = ("In India, section 33 of the BNSS requires people who know of a murder to inform the police or a "
           "Magistrate unless they have a reasonable excuse, and hiding evidence (BNS section 238) or sheltering "
           "the offender (BNS section 249) are offences.") if india else (
           "Helping to hide a death or shelter the person responsible is a crime in most countries.")
    aid = "Free legal aid: NALSA helpline 15100." if india else "Ask about free legal aid where you live."
    return (f"1. If the person may still be alive or anyone is in danger, call {emergency} now.\\n"
            "2. Do not help hide the body, weapon or messages, delete anything, or give a false story.\\n"
            "3. Keep yourself safe. Do not confront the person or meet them alone.\\n"
            "4. Tell the police what you know, and separate what you saw from what you were told.\\n"
            "5. Speak to a lawyer of your own as soon as you can, especially if you were present or helped in any way. "
            "Do not delay an emergency call to find one.\\n\\n" + law + " " + aid)
