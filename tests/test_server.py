import asyncio
import unittest
from pathlib import Path
import json

from src.annotation_mcp.server import read, write
from src.annotation_mcp.models import Page, Annotation, Container

class TestServer(unittest.TestCase):
    TEST_FILE = "test_notes.json"

    def setUp(self):        
        self.test_file_path = Path(self.TEST_FILE)
        if self.test_file_path.exists():
            self.test_file_path.unlink()

    def tearDown(self):
        if self.test_file_path.exists():
            self.test_file_path.unlink()

    async def test_write_and_read(self):
        pages = [
            Page(
                title="Test Page 1",
                description="This is a test page",
                annotations=[Annotation(text="Test annotation", check=False)],
            )
        ]

        await write(filename=self.TEST_FILE, pages=pages)

        read_pages = await read(filename=self.TEST_FILE)

        self.assertEqual(len(read_pages), 1)
        self.assertEqual(read_pages[0].title, "Test Page 1")
        self.assertEqual(read_pages[0].description, "This is a test page")
        self.assertEqual(len(read_pages[0].annotations), 1)
        self.assertEqual(read_pages[0].annotations[0].text, "Test annotation")
        self.assertEqual(read_pages[0].annotations[0].check, False)

if __name__ == "__main__":
    asyncio.run(unittest.main())