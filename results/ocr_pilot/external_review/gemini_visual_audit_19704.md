# Independent Visual Audit — BaDLAD Image 19704

**Project:** Character and Structural OCR Noise in Bangla Document-Based Question Answering: Retrieval Degradation and Evidence Reliability

**Image ID:** 19704

**Image filename:** f14c10ee-ca4d-45da-9e39-8805bf4c0165.png

**Review source:** Google Gemini

**Review type:** Independent qualitative visual assessment

**Review date:** 2026-12-29

## 1. Materials Reviewed

1. Original BaDLAD document image.
2. Tesseract OCR segmentation overlay (`ocr_line_segmentation_overlay_19704.webp`, as supplied to Gemini).

Note: Gemini did not receive the raw OCR text, TSV/HOCR output, or BaDLAD ground-truth annotations.

## 2. Gemini's Visual Assessment

### 2.1 Document layout

The document contains one continuous vertical text column, with an indented quotation and numbered sections (`এক :` and `দুই :`).

It is not a multi-column document.

### 2.2 Bounding-box alignment

The OCR bounding boxes are partially accurate, with localized clipping and box-edge overlap.

Most boxes track individual horizontal text lines. However, at least one green box appears to clip its left edge into the characters in the line beginning `সংক্রান্ত আলোচনায়...`. Several adjacent green boxes touch or overlap vertically.

### 2.3 Line grouping

There is no clear visual evidence of multiple printed lines being grouped into one OCR line. Each bounding box appears to correspond to an individual printed line.

### 2.4 Paragraph and block separation

The final line of the `দুই :` paragraph (`ধরনের অনুসন্ধিৎসু প্রবেশ ইতিবাচক হতে বাধ্য।`) appears in a magenta box, while the preceding lines appear in green.

The opening section also spans red and blue groups.

### 2.5 Possible paragraph grouping

The blue group appears to cover the initial prose, an indented quotation, and the continuation following the quotation.

This may indicate a single layout cluster containing multiple paragraphs. However, visual colour grouping alone cannot establish whether Tesseract assigned these regions to the same paragraph or block.

### 2.6 Reading order

The visible boxes follow a broadly top-to-bottom visual sequence.

Exact reading-order serialization cannot be determined from the images alone.

### 2.7 Other observations

Potential issues include:
- Left-edge bounding-box clipping.
- Vertical touching or overlap between adjacent boxes.
- A final paragraph line separated into a different visual group.

Colour differences do not automatically establish OCR errors. They may reflect the visualization or post-processing rules.

## 3. Gemini's Summary Table

| Issue | Evidence | Severity | Confidence |
|---|---|---|---|
| Left-edge bounding-box clipping | Green box cuts across initial characters of `সংক্রান্ত আলোচনায়...` | Medium | High |
| Vertical bounding-box overlap | Adjacent green boxes in the upper body touch or overlap | Low | High |
| Trailing-line block/color split | Final line of `দুই :` is magenta while preceding lines are green | Low | Medium |
| Multi-paragraph blue grouping | Blue boxes cover prose, an indented quotation, and trailing text | Low | Low |
| Character and reading-order noise | No raw OCR text, TSV/HOCR, or ground truth provided to Gemini | High | Low |

## 4. Research Team's Follow-up Notes

The following information is available from our own project files and was not available to Gemini during its visual assessment:

- Tesseract recognised 246 non-empty word records.
- The TSV contains 31 unique OCR lines.
- Tesseract produced four OCR blocks.
- BaDLAD provides eight paragraph annotations for this image.
- Annotations 416769–416771 overlap with Tesseract Block 2.
- Annotation 416772 spans two Tesseract paragraph IDs.
- Annotation 416776 overlaps Tesseract Blocks 3 and 4.
- The OCR line sequence progresses broadly from the top to the bottom of the page.

These observations are geometric and structural comparisons. They do not, by themselves, establish that every difference is an OCR error.

## 5. Provisional Classification

| Structural phenomenon | Current status |
|---|---|
| Paragraph grouping/merging | Candidate; requires validation |
| Paragraph splitting across OCR paragraph IDs | Candidate; requires validation |
| Block splitting | Candidate; requires validation |
| Reading-order disruption | Not observed so far |
| Bounding-box clipping | Visually reported; requires quantitative verification |
| Vertical bounding-box overlap | Visually reported; requires quantitative verification |

## 6. Limitations

1. This is a qualitative assessment of one document image.
2. The overlay is a visualization of Tesseract segmentation, not ground truth.
3. BaDLAD paragraph annotations and Tesseract OCR blocks represent different annotation levels.
4. Visual segmentation differences must not automatically be classified as structural OCR errors.
5. No conclusions about downstream retrieval or question-answering performance can be drawn from this image alone.

## 7. Next Research Actions

1. Quantitatively verify the suspected bounding-box clipping.
2. Measure adjacent OCR line-box overlap.
3. Establish operational definitions for paragraph merging, splitting, block splitting, and reading-order disruption.
4. Validate the classification protocol on additional BaDLAD images.
5. Preserve independent visual assessments separately from programmatic measurements.

---
**Record status:** Preliminary independent visual audit. Not a final experimental result.
