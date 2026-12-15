import pymupdf
import os


def process_resume(file_path):

    if not os.path.exists(file_path):
        raise FileNotFoundError("Resume File does not exist")

    file_size = os.path.getsize(file_path)

    if file_size > 5 * 1024 * 1024:
        raise ValueError("Resume file exceeds the 5MB limit")

    # Open and process the PDF document
    try:
        with pymupdf.open(file_path) as doc:

            if doc.needs_pass:
                raise ValueError("Password-protected PDFs are not supported")

            if doc.page_count > 5:
                raise ValueError("Resume exceeds the maximum limit of 5 pages")

            pages = []
            full_text = ""

            extracted_links = []
            ocr_required_pages = []
            pages_with_images = []

            for page_number, page in enumerate(doc, start=1):

                # Extract complete text from the current page
                text = page.get_text().strip()

                images = page.get_images()

                if images:
                    pages_with_images.append(page_number)

                if not text:
                    print(f"Page {page_number} has no extractable text")

                    if images:
                        print(f"Page {page_number} contains images.")
                        ocr_required_pages.append(page_number)
                    else:
                        print(f"Page {page_number} appears blank")

                elif images:
                    print(f"Page {page_number} contains both text and images.")

                full_text += text + "\n\n"

                # Extract hyperlinks
                links = page.get_links()

                # Extract words with their coordinates
                words = page.get_text("words")

                # Match visible text with hyperlink URLs
                for link in links:

                    # Get hyperlink rectangle and destination URL
                    link_rect = link["from"]
                    url = link.get("uri")

                    matched_words = []
                    label = None

                    # Skip links without a URL
                    if not url:
                        continue

                    for word in words:

                        # Convert word coordinates into a rectangle
                        word_rect = pymupdf.Rect(word[:4])

                        # Check whether hyperlink and word rectangles overlap
                        if link_rect.intersects(word_rect):

                            intersection = link_rect & word_rect

                            overlap_ratio = (
                                intersection.get_area() / word_rect.get_area()
                            )

                            if overlap_ratio > 0.5:
                                matched_words.append(word)

                    # Identify the surrounding label

                    if matched_words:

                        # Sort matched words from left to right
                        matched_words.sort(key=lambda word: word[0])

                        first_word = matched_words[0]

                        # Retrieve all words belonging to the same text line
                        line_words = sorted(
                            [
                                word for word in words
                                if word[5] == first_word[5]
                                and word[6] == first_word[6]
                            ],
                            key=lambda word: word[0]
                        )

                        # Reconstruct the complete text line
                        line_text = " ".join(
                            word[4] for word in line_words
                        )

                        # Get words appearing before the hyperlink on the same line
                        preceding_words = [
                            word for word in words
                            if word[5] == first_word[5]
                            and word[6] == first_word[6]
                            and word[2] <= first_word[0]
                        ]

                        if preceding_words:

                            # Find the nearest word before the hyperlink
                            previous_word = preceding_words[-1]

                            if previous_word[4].endswith(":"):
                                label = previous_word[4].rstrip(":")

                            elif previous_word[4] == "|" and len(preceding_words) >= 2:

                                possible_label = preceding_words[-2][4]

                                if possible_label.isalpha():
                                    label = possible_label


                        extracted_links.append({
                            "label": label,
                            "text": " ".join(
                                word[4] for word in matched_words
                            ),
                            "line_text": line_text,
                            "url": url,
                            "page_number": page_number,
                            "position": tuple(link_rect)
                        })

                # Store page-wise extracted text
                pages.append({
                    "page_number": page_number,
                    "text": text
                })

            if not full_text.strip():
                raise ValueError("PDF contains no extractable text")
            
            # Return structured resume information
            return {
                "full_text": full_text,
                "pages": pages,
                "hyperlinks": extracted_links,
                "ocr_required_pages": ocr_required_pages,
                "pages_with_images": pages_with_images,
                "extraction_status": "success"
            }

    except pymupdf.FileDataError as e:
        raise ValueError("Invalid or corrupted PDF file") from e


# --------------------------------------------------
# Testing
# --------------------------------------------------

# result = process_resume(
#     r'C:\AI Resume Analyzer V2\test_files\Sumit_Singh_Resume.pdf'
# )

# result = process_resume(
#     r"C:\AI Resume Analyzer V2\test_files\Sample_Resume_Aarav_Mehta.pdf"
# )


# result = process_resume(
#     r"C:\Users\Sumit\Downloads\test3.pdf"
# )

# print("\nFULL RESUME TEXT:")
# print(result["full_text"])

# print("\nPAGE-WISE TEXT:")
# for page in result["pages"]:
#     print(page)

# print("\nOCR REQUIRED PAGES:")
# print(result["ocr_required_pages"])

# print("\nPAGES WITH IMAGES:")
# print(result["pages_with_images"])

# print("\nEXTRACTED HYPERLINKS:")
# for link in result["hyperlinks"]:
#     print(link)
#     print("-" * 50)

# print(result["extraction_status"])


# print("\nHYPERLINK METADATA:")

# for link in result["hyperlinks"]:
#     print(link)
#     print("-" * 50)