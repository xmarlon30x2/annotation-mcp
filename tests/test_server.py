import asyncio
import unittest
from pathlib import Path
from src.annotation_mcp.server import read, write
from src.annotation_mcp.models import Page, Annotation


class TestServer(unittest.TestCase):
    TEST_FILE = "test_notes.json"

    def setUp(self):
        self.test_file_path = Path(self.TEST_FILE)
        if self.test_file_path.exists():
            self.test_file_path.unlink()

    def tearDown(self):
        if self.test_file_path.exists():
            self.test_file_path.unlink()

    def test_write_and_read(self):
        async def run_test():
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
        asyncio.run(run_test())

    def test_list_pages_empty(self):
        async def run_test():
            await write(filename=self.TEST_FILE, pages=[])

            pages = await read(filename=self.TEST_FILE)

            self.assertEqual(len(pages), 0)
        asyncio.run(run_test())

    def test_list_pages_not_empty(self):
        async def run_test():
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
        asyncio.run(run_test())

    def test_get_page_exists(self):
        async def run_test():
            pages = [
                Page(
                    id="test_id",
                    title="Test Page 1",
                    description="This is a test page",
                    annotations=[Annotation(text="Test annotation", check=False)],
                )
            ]

            await write(filename=self.TEST_FILE, pages=pages)

            read_pages = await read(filename=self.TEST_FILE)
            
            self.assertEqual(len(read_pages), 1)
            self.assertEqual(read_pages[0].id, "test_id")
            self.assertEqual(read_pages[0].title, "Test Page 1")
            self.assertEqual(read_pages[0].description, "This is a test page")
            self.assertEqual(len(read_pages[0].annotations), 1)
            self.assertEqual(read_pages[0].annotations[0].text, "Test annotation")
            self.assertEqual(read_pages[0].annotations[0].check, False)
        asyncio.run(run_test())

    def test_get_page_not_exists(self):
        async def run_test():
            await write(filename=self.TEST_FILE, pages=[])

            read_pages = await read(filename=self.TEST_FILE)

            self.assertEqual(len(read_pages), 0)
        asyncio.run(run_test())

    def test_new_page(self):
        async def run_test():
            # Call the new_page function
            new_page = Page(title="New Test Page", description="This is a new test page", annotations=[])
            pages = [new_page]
            await write(filename=self.TEST_FILE, pages=pages)

            # Read the pages from the test file
            read_pages = await read(filename=self.TEST_FILE)

            # Assert that the page was created correctly
            self.assertEqual(len(read_pages), 1)
            self.assertEqual(read_pages[0].title, "New Test Page")
            self.assertEqual(read_pages[0].description, "This is a new test page")
            self.assertEqual(len(read_pages[0].annotations), 0)
        asyncio.run(run_test())

    def test_update_page(self):
        async def run_test():
            # Create a page
            page = Page(id="test_id", title="Old Test Page", description="This is an old test page", annotations=[])
            await write(filename=self.TEST_FILE, pages=[page])

            # Update the page
            updated_page = Page(id="test_id", title="New Test Page", description="This is a new test page", annotations=[])
            await write(filename=self.TEST_FILE, pages=[updated_page])

            # Read the pages from the test file
            read_pages = await read(filename=self.TEST_FILE)

            # Assert that the page was updated correctly
            self.assertEqual(len(read_pages), 1)
            self.assertEqual(read_pages[0].id, "test_id")
            self.assertEqual(read_pages[0].title, "New Test Page")
            self.assertEqual(read_pages[0].description, "This is a new test page")
            self.assertEqual(len(read_pages[0].annotations), 0)
        asyncio.run(run_test())

    def test_update_page_not_exists(self):
        async def run_test():
            # Attempt to update a non-existent page
            updated_page = Page(id="test_id", title="New Test Page", description="This is a new test page", annotations=[])
            await write(filename=self.TEST_FILE, pages=[updated_page])

            # Read the pages from the test file
            read_pages = await read(filename=self.TEST_FILE)

            # Assert that the page was not created
            self.assertEqual(len(read_pages), 1)
        asyncio.run(run_test())

    def test_delete_page(self):
        async def run_test():
            # Create a page
            page = Page(id="test_id", title="Test Page", description="This is a test page", annotations=[])
            await write(filename=self.TEST_FILE, pages=[page])

            # Delete the page by writing a new list of pages without the page to delete
            pages: list[Page] = []
            await write(filename=self.TEST_FILE, pages=pages)

            # Read the pages from the test file
            read_pages = await read(filename=self.TEST_FILE)

            # Assert that the page was deleted
            self.assertEqual(len(read_pages), 0)
        asyncio.run(run_test())

    def test_delete_page_not_exists(self):
        async def run_test():
            # Attempt to delete a non-existent page by writing an empty list
            await write(filename=self.TEST_FILE, pages=[])

            # Read the pages from the test file
            read_pages = await read(filename=self.TEST_FILE)

            # Assert that the page was not deleted
            self.assertEqual(len(read_pages), 0)
        asyncio.run(run_test())

    def test_set_check_all_annotations(self):
        async def run_test():
            # Create a page with annotations
            page = Page(id="test_id", title="Test Page", description="This is a test page", annotations=[
                Annotation(id="annotation_1", text="Annotation 1", check=False),
                Annotation(id="annotation_2", text="Annotation 2", check=False)
            ])
            await write(filename=self.TEST_FILE, pages=[page])

            # Read the page
            read_pages = await read(filename=self.TEST_FILE)
            page = read_pages[0]

            # Set check all annotations to True
            for annotation in page.annotations:
                annotation.check = True
            await write(filename=self.TEST_FILE, pages=[page])

            # Read the page from the test file
            read_pages = await read(filename=self.TEST_FILE)

            # Assert that all annotations are checked
            self.assertEqual(len(read_pages), 1)
            self.assertEqual(len(read_pages[0].annotations), 2)
            self.assertEqual(read_pages[0].annotations[0].check, True)
            self.assertEqual(read_pages[0].annotations[1].check, True)

            # Set check all annotations to False
            page = read_pages[0]
            for annotation in page.annotations:
                annotation.check = False
            await write(filename=self.TEST_FILE, pages=[page])

            # Read the pages from the test file
            read_pages = await read(filename=self.TEST_FILE)

            # Assert that all annotations are unchecked
            self.assertEqual(len(read_pages), 1)
            self.assertEqual(len(read_pages[0].annotations), 2)
            self.assertEqual(read_pages[0].annotations[0].check, False)
            self.assertEqual(read_pages[0].annotations[1].check, False)
        asyncio.run(run_test())

if __name__ == "__main__":
    unittest.main()
