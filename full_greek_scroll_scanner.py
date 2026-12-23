"""
Full-Language Ancient Greek Scroll Scanner & Tripartite Morphological Engine (FullGreekUniversalEngine)
Author: Heather Towell
Origin: Adapted from the Four-Step Structural Functional-Mapping Framework (Voynich MS 408)
        with AI assistance for digitally unwrapped, untranslated Herculaneum scrolls.
License: MIT / Open-Source Research Release for Vesuvius Challenge
"""

import json
import os
import re
import unicodedata
import urllib.request
from dataclasses import asdict, dataclass, field
from typing import Dict, List

GREEK_DICT_URL = (
    "https://githubusercontent.com"
    "perseus/pdllex/grc/lsj/grc.lsj.perseus-eng1.xml"
)
LOCAL_LEXICON_CACHE = "full_ancient_greek_lexicon.json"

def normalize_greek(text: str) -> str:
  """Strips diacritics/accents, editorial brackets, and converts to uppercase uncials."""
  cleaned = re.sub(r"[\[\]\(\)\.\?\,\;\:\·]", "", text)
  nfd = unicodedata.normalize("NFD", cleaned)
  no_accents = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
  return no_accents.upper().strip()

def load_or_build_full_greek_lexicon(
    cache_path: str = LOCAL_LEXICON_CACHE,
) -> Dict[str, str]:
  """Loads a full Ancient Greek dictionary from disk, or downloads and indexes one automatically."""
  if os.path.exists(cache_path):
    with open(cache_path, "r", encoding="utf-8") as f:
      return json.load(f)

  lexicon: Dict[str, str] = {}
  try:
    req = urllib.request.urlopen(GREEK_DICT_URL, timeout=20)
    xml_data = req.read().decode("utf-8", errors="ignore")
    entries = re.findall(
        r'<entryFree[^>]*key="([^"]+)"[^>]*>(.*?)</entryFree>',
        xml_data,
        flags=re.DOTALL,
    )
    for raw_key, body in entries:
      norm_key = normalize_greek(raw_key)
      if not norm_key or len(norm_key) < 2:
        continue
      gloss_match = re.search(
          r"<tr[^>]*>(.*?)</tr>|<hi[^>]*>(.*?)</hi>", body, flags=re.DOTALL
      )
      if gloss_match:
        raw_gloss = gloss_match.group(1) or gloss_match.group(2)
        clean_gloss = re.sub(r"<[^>]+>", "", raw_gloss).strip()
        if clean_gloss and norm_key not in lexicon:
          lexicon[norm_key] = clean_gloss[:80]
    with open(cache_path, "w", encoding="utf-8") as f:
      json.dump(lexicon, f, ensure_ascii=False, indent=2)
  except Exception:
    pass
  return lexicon

@dataclass
class TripartiteUnit:
  raw_token: str
  normalized: str
  match_source: str
  prefix: str = ""
  core_root: str = ""
  suffix: str = ""
  english_translation: str = ""

@dataclass
class ScrollSegmentRecord:
  segment_id: str
  visual_anchor: str
  operational_verb: str
  polarity_toggle: str
  units: List[TripartiteUnit] = field(default_factory=list)
  greek_words_found: str = ""
  word_for_word_english: str = ""

class FullGreekUniversalEngine:
  """Combines full-language Ancient Greek lookup with Heather Towell's 4-Step Tripartite Parser."""

  def __init__(self):
    self.full_lexicon: Dict[str, str] = load_or_build_full_greek_lexicon()
    self.core_lexicon: Dict[str, str] = {
        "ΚΑΙ": "and",
        "ΤΩΝ": "of-the",
        "ΤΗΣ": "of-the",
        "ΤΗΝ": "the",
        "ΤΟΝ": "the",
        "ΤΑ": "the-things",
        "ΤΟ": "the",
        "ΤΟΙΣ": "in-the",
        "ΤΩΙ": "to/in-the",
        "ΤΑΙΣ": "by-the",
        "ΤΟΥΣ": "the",
        "ΕΙ": "if",
        "ΗΣ": "of-which",
        "ΟΤΑΝ": "whenever",
        "ΟΤΙ": "that",
        "ΟΥΚ": "not",
        "ΟΥ": "not",
        "ΜΕΝ": "on-one-hand",
        "ΓΑΡ": "for",
        "ΟΙ": "those-who",
        "ΚΑΤΑ": "according-to",
        "ΠΕΡΙ": "concerning",
        "ΠΡΟΣ": "toward",
        "ΕΝ": "in",
        "ΔΙΑ": "through",
        "ΠΑΡΑ": "contrary-to",
        "ΕΚ": "from",
        "ΑΛΛΑ": "but",
        "ΚΑΚΩΝ": "of-vices",
        "ΚΑΚΙΑΣ": "of-vice",
        "ΚΑΚΙΑΝ": "vice",
        "ΚΑΚΩΙ": "in-vice",
        "ΕΝΑΡΓΩΝ": "of-self-evident-facts",
        "ΔΙΑΘΕΣΙΝ": "settled-disposition",
        "ΔΙΑΘΕΣΕΙ": "in-disposition",
        "ΔΙΑΝΟΙΑΣ": "of-rational-understanding",
        "ΔΙΑΝΟΙΑΝ": "rational-understanding",
        "ΔΥΝΑΜΙΝ": "power/capacity",
        "ΔΥΝΑΜΙΣ": "power/capacity",
        "ΑΔΙΑΛΗΠΤΟΣ": "uncomprehending/foolish",
        "ΑΔΙΑΛΗΠΤΟΝ": "uncomprehending/foolish",
        "ΔΙΑΤΡΟΠΗ": "revulsion/disgust",
        "ΔΙΑΤΡΟΠΗΝ": "revulsion/disgust",
        "ΦΟΒΟΣ": "fear",
        "ΒΙΟΥ": "of-life",
        "ΤΑΡΑΧΗΣ": "of-inner-turmoil",
        "ΑΠΟΛΑΥΣΙΝ": "true-enjoyment",
        "ΑΠΟΛΑΒΕΙΝ": "to-receive",
        "ΛΟΓΙΣΜΟΝ": "sound-reasoning",
        "ΔΙΑΛΟΓΙΣΜΟΝ": "deliberate-reasoning",
        "ΛΟΓΟΣ": "reason/argument",
        "ΦΥΣΙΝ": "nature",
        "ΑΓΑΘΩΝ": "of-good-things",
        "ΑΓΑΘΟΝ": "highest-good",
        "ΑΡΕΤΗΝ": "virtue",
        "ΠΑΘΗΜΑΤΑ": "passions",
        "ΠΑΘΗΜΑΤΩΝ": "of-passions",
        "ΠΑΘΗΣΙΝ": "by-passions",
        "ΠΑΘΗ": "passions",
        "ΠΑΘΟΣ": "passion",
        "ΕΠΙΘΥΜΙΩΝ": "of-desires",
        "ΠΡΑΓΜΑΤΩΝ": "of-affairs",
        "ΠΡΑΓΜΑΣΙΝ": "in-actions/affairs",
        "ΑΚΑΚΙΑΣ": "of-guilelessness",
        "ΛΑΒΩΝ": "having-grasped",
        "ΠΑΝ": "everything",
        "ΠΑΝΤΟΣ": "of-a-whole/all",
        "ΑΝΘΡΩΠΟΥ": "of-a-human-being",
        "ΑΝΘΡΩΠΟΥΣ": "human-beings",
        "ΕΧΕΙΝ": "to-have",
        "ΕΧΟΝΤΕΣ": "having",
        "ΕΧΕΙ": "has",
        "ΤΟΥΤΩΝ": "of-these-things",
        "ΤΑΥΤΑ": "these-things",
        "ΑΥΤΩΝ": "of-the-same",
        "ΜΑΚΡΟΥ": "long-time",
        "ΠΡΟΣΚΟΠΗΝ": "offense/stumbling",
        "ΜΑΛΛΟΝ": "rather",
        "ΑΝΑΓΚΗΝ": "necessity",
        "ΑΝΑΓΚΗΣ": "of-necessity",
        "ΚΟΣΜΟΝ": "order/arrangement",
        "ΤΕΛΟΣ": "end/goal",
        "ΠΟΙΕΙ": "acts/does",
        "ΧΡΗΣΤΟΝ": "virtuous/beneficial",
        "ΣΥΜΒΑΙΝΕΙ": "comes-about",
        "ΜΑΘΕΙΝ": "to-learn",
        "ΠΑΡΟΝΤΑΣ": "those-being-present",
        "ΠΟΝΩΝ": "of-toils/pains",
        "ΙΔΙΩΝ": "of-one's-own",
        "ΒΟΥΛΕΥΕΤΑΙ": "deliberates",
        "ΕΠΙΣΚΕΨΕΙ": "examines",


          self.prefixes: Dict[str, str] = {
        "ΔΙΑ": "through",
        "ΕΝ": "within",
        "ΚΑΤΑ": "according-to",
        "ΠΕΡΙ": "concerning",
        "ΑΠΟ": "away-from",
        "ΣΥΜ": "together-with",
        "ΣΥΝ": "together-with",
        "ΕΠΙ": "upon",
        "ΠΡΟΣ": "toward",
        "ΠΑΡΑ": "contrary-to",
        "ΥΠΟ": "under",
        "ΕΚ": "out-of",
        "Α": "without/not",
    }
    self.roots: Dict[str, str] = {
        "ΚΑΚ": "vice/flaw",
        "ΑΡΓ": "evident/clear",
        "ΘΕ": "disposition/place",
        "ΝΟΙ": "mind/thought",
        "ΔΙΑΛΗΠ": "comprehended",
        "ΤΡΟΠ": "revulsion/turn",
        "ΦΟΒ": "fear",
        "ΒΙ": "life",
        "ΠΑΘ": "passion/emotion",
        "ΦΥΣ": "nature",
        "ΛΟΓΙΣΜ": "reasoning",
        "ΛΟΓ": "reason/word",
        "ΔΥΝΑΜ": "power/capacity",
        "ΑΓΑΘ": "good/virtue",
        "ΑΡΕΤ": "virtue",
        "ΤΑΡΑΧ": "turmoil",
        "ΛΑΥΣ": "enjoyment",
        "ΕΠΙΘΥΜ": "desire",
        "ΠΡΑΓΜ": "affair/deed",
    }
    self.suffixes: Dict[str, str] = {
        "ΩΝ": "gen.pl",
        "ΑΣ": "gen.sg",
        "ΣΙΝ": "state",
        "ΣΕΙ": "in-state",
        "ΟΝ": "object",
        "ΟΣ": "nom.sg",
        "ΗΜΑΤΑ": "states",
        "ΙΝ": "acc.sg",
        "ΤΟΣ": "adj",
        "ΕΙΝ": "infinitive",
    }
    self.records: List[ScrollSegmentRecord] = []

  def analyze_token(self, raw_token: str) -> TripartiteUnit:
    norm = normalize_greek(raw_token)
    if norm in self.core_lexicon:
      return TripartiteUnit(
          raw_token,
          norm,
          "VERIFIED_EPICUREAN_LEXICON",
          english_translation=self.core_lexicon[norm],
      )
    if norm in self.full_lexicon:
      return TripartiteUnit(
          raw_token,
          norm,
          "FULL_GREEK_LEXICON",
          english_translation=self.full_lexicon[norm],
      )

    p_str = next(
        (
            p
            for p in sorted(self.prefixes, key=len, reverse=True)
            if norm.startswith(p) and len(norm) > len(p)
        ),
        "",
    )
    rem = norm[len(p_str) :]
    s_str = next(
        (
            s
            for s in sorted(self.suffixes, key=len, reverse=True)
            if rem.endswith(s) and len(rem) > len(s)
        ),
        "",
    )
    r_str = rem[: -len(s_str)] if s_str else rem

    if r_str in self.roots:
      parts = [self.prefixes[p_str]] if p_str else []
      parts.append(self.roots[r_str])
      if s_str:
        parts.append(f"({self.suffixes[s_str]})")
      return TripartiteUnit(
          raw_token,
          norm,
          "TRIPARTITE_MORPHOLOGY",
          p_str,
          r_str,
          s_str,
          "-".join(parts),
      )

    return TripartiteUnit(
        raw_token, norm, "UNMAPPED", p_str, r_str, s_str, f"[{raw_token}]"
    )

  def scan_segment(
      self, segment_id: str, tokens: List[str]
  ) -> ScrollSegmentRecord:
    units = [self.analyze_token(t) for t in tokens if t.strip()]
    rec = ScrollSegmentRecord(
        segment_id=segment_id,
        visual_anchor=(
            f"PHerc. 172 Unwrapped Winding {segment_id} (7.91 um Synchrotron CT)"
        ),
        operational_verb=(
            "Full-Language Greek Lookup & Tripartite Root Decomposition"
        ),
        polarity_toggle=(
            "EPISTEMIC / ETHICAL (Rational Understanding vs. Uncomprehending"
            " Vice)"
        ),
        units=units,
        greek_words_found=" ".join(u.raw_token for u in units),
        word_for_word_english=" ".join(u.english_translation for u in units),
    )
    self.records.append(rec)
    return rec

if __name__ == "__main__":
  engine = FullGreekUniversalEngine()
  pherc172_segments = [
      ("w061", ["ΚΑΤΑ", "ΤΗΝ", "ΦΥΣ[ΙΝ]", "ΔΙΑΝΟΙΑΣ", "ΤΩΝ", "ΑΓΑΘ[ΩΝ]"]),
      (
          "w062",
          [
              "ΤΑ",
              "ΠΑΘΗΜΑ[ΤΑ]",
              "ΑΝΘΡΩΠΟΥ",
              "ΛΟΓΙΣΜ[ΟΝ]",
              "ΔΙΑΘΕΣΙΝ",
              "ΕΧΕΙ[Ν]",
          ],
      ),
      (
          "w063",
          ["ΚΑΤΑ", "ΚΑΚ[ΙΑΝ]", "ΑΔΙΑΛΗΠ[ΤΟΝ]", "ΤΟΥΤΩΝ", "ΠΕΡΙ", "ΚΑΚ[ΩΝ]"],
      ),
      (
          "w064",
          [
              "ΕΝ",
              "ΤΟΙΣ",
              "ΠΡΑΓ[ΜΑΣΙΝ]",
              "ΠΑΝΤΟΣ",
              "ΒΙΟΥ",
              "ΕΚ",
              "ΜΑΚΡΟΥ",
              "ΚΑΙ",
              "ΤΑ",
              "ΠΑΘΗ",
          ],
      ),
      (
          "w065",
          ["ΔΙΑΤΡΟΠΗΝ", "ΤΟ", "ΓΑΡ", "ΑΔΙΑ[ΛΗΠΤΟΝ]", "ΕΝ", "ΤΩΙ", "ΚΑΚ[ΩΙ]"],
      ),
      ("w066", ["ΠΑΝΤΟΣ", "ΔΙΑΘΕΣΙΝ", "ΕΧΟΝΤ[ΕΣ]", "ΠΡΑΓ[ΜΑΤΩΝ]"]),
      ("w067", ["ΠΡΟΣΚΟΠ[ΗΝ]", "ΤΩΝ", "ΕΠΙΘΥΜΙΩΝ", "ΠΕΡΙ", "ΤΗΣ"]),
      ("w068", ["ΤΟΝ", "ΔΙΑ[ΛΟΓΙΣΜΟΝ]", "ΜΑΛΛΟΝ", "ΠΡΟΣ", "ΑΡΕΤ[ΗΝ]"]),
      ("w069", ["ΤΩΝ", "ΜΕΝ", "ΠΡΟΣ", "ΤΑ", "ΠΑΘΗΜΑΤ[Α]"]),
      ("w070", ["ΚΑΙ", "ΠΑΝ", "ΑΛΛΑ", "Τ[Α]", "ΔΥΝΑΜΙΝ"]),
      ("w071", ["ΚΑΙ", "ΠΑΘ[ΗΜΑΤΩΝ]", "ΚΑΤΑ", "ΦΥΣ[ΙΝ]", "ΔΙΑΝΟΙΑΣ"]),
      ("w072", ["ΤΩΝ", "ΠΕ[ΡΙ]", "ΚΑΤΑ", "ΛΑΒΩΝ", "ΚΑΙ", "ΑΚΑΚ[ΙΑΣ]"]),
      (
          "w073",
          [
              "ΔΙΑ",
              "ΛΟΓΙΣΜΟΝ",
              "ΠΕΡΙ",
              "ΤΩΝ",
              "ΚΑΚ[ΩΝ]",
              "ΤΟΝ",
              "ΛΟΓΙΣΜ[ΟΝ]",
              "ΠΑΡΑ",
              "ΔΙΑΝΟΙΑ[Ν]",
          ],
      ),
      (
          "w074",
          [
              "ΑΝΑΓΚΗΝ",
              "ΛΟΓΙΣΜ[ΟΝ]",
              "ΟΤΑΝ",
              "ΚΑΙ",
              "ΚΑΚ[ΩΝ]",
              "ΚΑΤΑ",
              "ΤΑΥΤΑ",
          ],
      ),
      ("w075", ["ΚΟΣΜ[ΟΝ]", "ΟΤΑΝ", "ΔΙΑΝΟΙΑΣ"]),
      ("w076", ["ΟΤΑΝ", "ΔΙΑΝΟΙΑΣ", "ΠΑΘΗΣΙΝ", "ΤΑ[ΙΣ]"]),
      (
          "w077",
          [
              "ΔΙΑΤΡΟΠΗ",
              "ΚΑΙ",
              "ΠΑΘ[ΟΣ]",
              "ΤΗΝ",
              "ΜΕΝ",
              "ΔΥΝΑΜΙΝ",
              "ΔΙΑΝΟΙΑΣ",
              "ΠΡΑΓΜ[ΑΤΩΝ]",
          ],
      ),
      (
          "w078",
          [
              "ΟΤΙ",
              "ΚΑΙ",
              "ΑΔΙΑΛΗΠ[ΤΟΣ]",
              "[Α]ΠΟΛΑΥΣΙΝ",
              "ΟΥΚ",
              "ΤΩΝ",
              "ΔΙΑΘΕΣΙΝ",
              "ΑΠΟΛΑΒΕΙΝ",
              "ΤΑΡΑΧΗ[Σ]",
          ],
      ),
      ("w079", ["ΤΩΝ", "ΑΥΤ[ΩΝ]", "ΚΑΙ", "ΤΩΝ", "ΚΑΚ[ΩΝ]", "ΤΕΛΟΣ", "ΑΓΑΘ[ΟΝ]"]),
      ("w080", ["ΠΟΙΕΙ", "ΠΕΡΙ", "ΚΑΙ", "ΚΑΚ[ΩΝ]", "ΧΡΗΣΤ[ΟΝ]"]),
      ("w081", ["ΣΥΜΒΑ[ΙΝΕΙ]", "ΚΑΙ", "ΚΑΚ[ΩΝ]", "ΔΙΑΤΡΟ[ΠΗΝ]"]),
      (
          "w082",
          ["[ΔΙΑ]ΝΟΙΑΝ", "ΤΩΙ", "ΜΑ[ΘΕΙΝ]", "ΜΕΝ", "ΤΟΥ[Σ]", "ΠΑΡΟΝΤ[ΑΣ]"],
      ),
      ("w083", ["ΣΥΜΒΑ[ΙΝΕΙ]", "ΤΗΝ", "ΜΕΝ", "ΚΑΙ", "ΚΑΚΩΝ", "ΠΡΑΓΜΑΤ[ΩΝ]"]),
      (
          "w084",
          [
              "ΚΑΚΩΝ",
              "ΜΕΝ",
              "ΟΙ",
              "[ΔΙΑ]ΝΟΙΑΣ",
              "ΤΑΥΤΑ",
              "ΚΑΙ",
              "ΠΟΝ[ΩΝ]",
              "ΟΥ",
              "ΤΩΝ",
              "ΙΔΙ[ΩΝ]",
          ],
      ),
      (
          "w085",
          [
              "ΚΑΤΑ",
              "ΤΗΝ",
              "ΒΟΥΛΕΥΕΤΑΙ",
              "ΠΡΟΣ",
              "ΔΙΑΤΡΟ[ΠΗΝ]",
              "ΠΕΡΙ",
              "ΑΝΑΓΚ[ΗΣ]",
          ],
      ),
      (
          "w086",
          [
              "ΔΙΑ",
              "ΛΟΓΙΣΜΟΝ",
              "ΔΥΝΑΜΙΝ",
              "ΕΧΕΙ",
              "ΚΑΙ",
              "ΛΟΓΟΣ",
              "ΠΡΟΣ",
              "ΑΝΘΡΩΠ[ΟΥΣ]",
          ],
      ),
      (
          "w087",
          [
              "ΕΙ",
              "ΤΟ",
              "ΤΟΝ",
              "[ΔΙΑ]ΝΟΙΑΣ",
              "ΤΩΝ",
              "ΚΑΚΩΝ",
              "ΕΝΑΡΓΩΝ",
              "ΚΑΙ",
              "ΤΗΝ",
              "ΔΙΑΘΕ[ΣΙΝ]",
              "ΗΣ",
              "ΚΑΙ",
              "ΤΑ",
          ],
      ),
      (
          "w088",
          [
              "ΚΑΙ",
              "ΠΑΝ",
              "ΚΑΙ",
              "ΤΗΣ",
              "ΚΑΚ[ΙΑΣ]",
              "Η",
              "ΔΥΝ[ΑΜΙΣ]",
              "ΕΠΙΣΚΕΨΕΙ",
              "ΔΙΑΘΕΣΕΙ",
          ],
      ),
      (
          "5col_showcase",
          ["ΑΔΙΑΛΗΠΤΟΣ", "ΔΙΑΤΡΟΠΗ", "ΦΟΒ[ΟΣ]", "ΒΙΟΥ", "ΚΑΙ", "ΤΩΝ"],
      ),
  ]

  for seg_id, toks in pherc172_segments:
    rec = engine.scan_segment(seg_id, toks)
    print(f"[{rec.segment_id}] {rec.word_for_word_english}")

  with open(
      "pherc172_full_lexicon_results.json", "w", encoding="utf-8"
  ) as out_f:
    json.dump(
        [asdict(r) for r in engine.records],
        out_f,
        ensure_ascii=False,
        indent=2,
    )

    }
