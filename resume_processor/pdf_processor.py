import pymupdf


def process_resume(file_path):

    # Open the PDF document
    doc = pymupdf.open(file_path)

    # Currently processing the first page
    page = doc[0]

    pages = []

    # Extract complete text from the page
    text = page.get_text()

    # Store page-wise extracted text
    pages.append({
        "page_number": 1,
        "text": text
    })

    # --------------------------------------------------
    # Extract Hyperlinks
    # --------------------------------------------------

    links = page.get_links()

    # --------------------------------------------------
    # Extract Words with Their Coordinates
    # --------------------------------------------------

    words = page.get_text("words")

    # --------------------------------------------------
    # Match Visible Text with Hyperlink URLs
    # --------------------------------------------------

    extracted_links = []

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
                "page_number": 1,
                "position": tuple(link_rect)
            })

    # --------------------------------------------------
    # Return Structured Resume Information
    # --------------------------------------------------

    return {
        "full_text": text,
        "pages": pages,
        "hyperlinks": extracted_links
    }

# --------------------------------------------------
# Testing
# --------------------------------------------------

result = process_resume(
    r'C:\AI Resume Analyzer V2\test_files\Sumit_Singh_Resume.pdf'
)

print("\nFULL RESUME TEXT:")
print(result["full_text"])

print("\nPAGE-WISE TEXT:")
for page in result["pages"]:
    print(page)

print("\nEXTRACTED HYPERLINKS:")
for link in result["hyperlinks"]:
    print(link)
    print("-" * 50)