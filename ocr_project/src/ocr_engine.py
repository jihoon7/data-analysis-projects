import easyocr


class OCREngine:
    def __init__(self):
        self.reader = easyocr.Reader(["ko", "en"], gpu=False)

    def read_text(self, image):
        return self.reader.readtext(image, detail=1)