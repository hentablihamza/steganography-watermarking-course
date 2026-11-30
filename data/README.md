# Course images

Every image the course uses is cached here as a small PNG so the notebooks
run **offline**.  There are no downloads at runtime.  Each example uses one
of these pictures (or a tiny synthetic pattern for a step-by-step calculation).

| File | Shape | What it is | Source |
|---|---|---|---|
| `peppers.png` | 512×512, colour | The standard “peppers” test image; used as the cover for LSB hiding | USC-SIPI Image Database, Miscellaneous volume, catalog 4.2.07 |
| `baboon.png` | 512×512, colour | The standard “baboon” / mandrill test image; a 128×128 crop-resize is hidden inside peppers | USC-SIPI Image Database, Miscellaneous volume, catalog 4.2.03 |
| `certificate.png` | 768×1024, colour | A *sample* diploma from the fictional University of Meridian, awarded to a fictional graduate; clearly marked as a teaching document, not a real diploma | Generated for this course (`scripts/generate_assets.py`) |
| `logo.png` | 256×256, colour | A circular “UM / Meridian” monogram used as a visible and LSB watermark | Generated for this course (`scripts/generate_assets.py`) |

The USC-SIPI images were retrieved from the database at
https://sipi.usc.edu/database/ (volume “misc”) and stored here as 512×512
PNG files for educational use in this course.  They also appear in the
related [practical-image-processing-course](https://github.com/hentablihamza/practical-image-processing-course).

The diploma and the logo are synthetic.  The university, the graduate, the
signatures and the seal are all fictional.  They exist so the watermarking
notebooks can show *why* a certificate is marked (proof of authenticity and
ownership, and evidence if a name or a grade is edited).

This file is a provenance / attribution note only.
