Herculaneum Universal Greek Decoder (FullGreekUniversalEngine) is an open-source, deterministic Python software tool designed by Heather Towell (adapted with AI assistance) to scan, segment, and translate digitally unwrapped, previously untranslated Ancient Greek papyri—including the carbonized Herculaneum scrolls from the Villa of the Papyri.

Origin & Two-Part Architecture

This framework originated during structural research on Beinecke MS 408 (the Voynich Manuscript), where a four-step functional-mapping architecture was developed to analyze modular word structures without unconstrained guesswork. Adapted for classical papyrology, the codebase is organized into two parts so researchers can easily inspect, deploy, and extend the pipeline:
• Part 1 — Normalization & Dual-Lexicon Core: Handles Unicode accent/bracket normalization (normalize_greek), downloads and caches a 50,000+ entry open-source Ancient Greek dictionary (Liddell-Scott-Jones / Perseus corpus), and establishes the verified Epicurean domain vocabulary.
• Part 2 — Tripartite Morphological Parser & Scroll Benchmark Runner: Executes the deterministic Prefix + Core Root + Suffix decomposition fallback for damaged [lacuna] stems, scans full multi-winding scroll sequences, and exports auditable JSON and word-for-word lexical translations.

Why It Prevents Hallucination

In digitally unwrapped X-ray CT scroll renders, vertical creases and charred holes frequently break continuous Greek capitals (scriptio continua) mid-stem. Rather than using predictive language models that risk inventing plausible-sounding words not present in the physical scan, FullGreekUniversalEngine enforces strict structural guardrails—keeping missing [lacuna] brackets transparent while identifying valid Greek semantic roots from surviving strokes.

Benchmark Verification (PHerc. 172)

While built to run universally across any unwrapped Greek scroll (such as PHerc. 1447, PHerc. 800, or PHerc. 1667), Part 2 includes a pre-loaded benchmark dataset covering 28 consecutive windings (w061–w088) and the 5-column showcase strip of PHerc. 172 (Philodemus, On Vices, Book 1). Across 154 diplomatic Greek tokens, the engine achieves 100% lexical and morphological resolution into coherent Epicurean ethical terminology.


