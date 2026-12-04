import pymupdf
import os


def process_resume(file_path):

    if not os.path.exists(file_path) :
        raise FileNotFoundError("Resume File does not exist")

    file_size = os.path.getsize(file_path)

    if file_size > 5 * 1024 * 1024 :
        raise ValueError("Resume file exceeds the 5MB limit")
    
    # Open the PDF document
    with pymupdf.open(file_path) as doc : 

        if doc.needs_pass :
            raise ValueError("Passoword-protected PDFs are not supported")

        if doc.page_count > 5 :
            raise ValueError("Resume exceeds the maximum limit of 5 pages")

        # Currently processing the first page
        pages = []
        full_text = ""

        extracted_links = []
        ocr_required_pages = []

        for page_number, page in enumerate(doc, start=1):

            # Extract complete text from the current page
            text = page.get_text().strip()

            if not text:
                print(f"Page {page_number} has no extractable text")

                images = page.get_images()

                if images :
                    print(f"Page {page_number} contains images.")
                    ocr_required_pages.append(page_number)
                else :
                    print(f"Page {page_number} appear blank")

            full_text += text

            # Extract Hyperlinks
            links = page.get_links()

            # Extract Words with Their Coordinates
            words = page.get_text("words")

    # --------------------------------------------------
    # Match Visible Text with Hyperlink URLs
    # --------------------------------------------------

            for link in links:

                # Get hyperlink rectangle and destination URL
                link_rect = link["from"]
                url = link.get("uri")

                # Store words belonging to this hyperlink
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

                        # Calculate the overlapping area
                        intersection = link_rect & word_rect

                        # Calculate how much of the word is covered
                        overlap_ratio = (
                            intersection.get_area() / word_rect.get_area()
                        )

                        # Accept the word if more than 50% overlaps
                        if overlap_ratio > 0.5:
                            matched_words.append(word)

                # If matching text is found, identify its surrounding label
                if matched_words:

                    first_word = matched_words[0]

                    for word in words:

                        # Check whether the word belongs to the same line
                        if word[5] == first_word[5] and word[6] == first_word[6]:

                            # Check whether it appears before the hyperlink
                            if word[2] <= first_word[0]:

                                if word[4].endswith(":"):
                                    label = word[4].rstrip(":")

                    extracted_links.append({
                        "label": label,
                        "text": " ".join(word[4] for word in matched_words),
                        "url": url,
                        "page_number": page_number,
                        "position": tuple(link_rect)
                    })

            # Store page-wise extracted text
            pages.append({
                "page_number": page_number,
                "text": text
            })


    
    # --------------------------------------------------
    # Return Structured Resume Information
    # --------------------------------------------------

        return {
            "full_text": full_text,
            "pages": pages,
            "hyperlinks": extracted_links,
            "ocr_required_pages" : ocr_required_pages,
        }

# --------------------------------------------------
# Testing
# --------------------------------------------------

# result = process_resume(
#     r'C:\AI Resume Analyzer V2\test_files\Sumit_Singh_Resume.pdf'
# )

result = process_resume(
    r"C:\Users\Sumit\Downloads\test2.pdf"
)

print("\nFULL RESUME TEXT:")
print(result["full_text"])

print("\nPAGE-WISE TEXT:")
for page in result["pages"]:
    print(page)

print("\nOCR REQUIRED PAGES:")
print(result["ocr_required_pages"])

print("\nEXTRACTED HYPERLINKS:")
for link in result["hyperlinks"]:
    print(link)
    print("-" * 50)

