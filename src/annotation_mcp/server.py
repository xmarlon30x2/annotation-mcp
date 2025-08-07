from pathlib import Path
from typing import Any, Literal
from mcp.server.fastmcp import FastMCP
from .models import Annotation, Page, PageResume, Container

async def read(filename: str) -> list[Page]:
    try:
        with open(filename, mode='r', encoding='utf-8') as file:
            data = file.read()
    except FileNotFoundError:
        return []
    return Container.model_validate_json(data).pages

async def write(filename: str, pages: list[Page]) -> None:
    with open(filename, mode='w', encoding='utf-8') as file:
        data = Container(pages=pages).model_dump_json()
        file.write(data)

def serve(
        filename: str | None = None,
        transport: Literal['stdio', 'sse'] | None = None
    ):
    filename = filename or str(Path.home() / 'notes.json')
    mcp = FastMCP(name='Annotation MCP')

    @mcp.tool(name='list_pages')
    async def _() -> list[PageResume]:
        """Devuelve un resumen todas las paginas"""
        return [
            PageResume.model_validate(page.model_dump())
            for page in await read(filename=filename)
        ]

    @mcp.tool(name='get_page')
    async def _(page_id: str) -> Page | dict[str, str]:
        """Devuelve una pagina"""
        pages = await read(filename=filename)
        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}
        
        return page

    @mcp.tool(name='new_page')
    async def _(
            title: str,
            description: str,
            annotations: list[Annotation] | None = None
        ) -> Page:
        """Crea una pagina"""
        page = Page(
            title=title,
            description=description,
            annotations=annotations or []
        )
        pages = await read(filename=filename)
        pages.append(page)
        await write(filename=filename, pages=pages)
        return page

    @mcp.tool(name='update_page')
    async def _(
            page_id: str,
            title: str,
            description: str
        ) -> Page | dict[str, str]:
        """Actualiza una pagina"""
        pages = await read(filename=filename)
        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}
        
        page.title = title
        page.description = description
        await write(filename=filename, pages=pages)
        return page

    @mcp.tool(name='delete_page')
    async def _(
            page_id: str
        ) -> dict[str, Any]:
        """Elimina una pagina"""
        pages = await read(filename=filename)
        pages = [
            page
            for page in pages
            if page.id != page_id
        ]
        await write(filename=filename, pages=pages)
        return {'detail': f'Page "{page_id}" deleted'}

    @mcp.tool(name='set_check_all_annotations')
    async def _(
            page_id: str,
            check: bool
        ) -> dict[str, Any]:
        """Marca o desmarca todas las anotaciones de una pagina"""
        pages = await read(filename=filename)

        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}
        
        for annotation in page.annotations:
            annotation.check = check
        
        await write(filename=filename, pages=pages)
        return {'detail': f'All annotation of page "{page_id}" {"checked" if check else "unchecked"}'}

    @mcp.tool(name='set_check_annotations')
    async def _(
            page_id: str,
            annotation_id: str,
            check: bool
        ) -> dict[str, Any]:
        """Marca o desmarca una anotacion en una pagina"""
        pages = await read(filename=filename)

        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}
        
        for annotation in page.annotations:
            if annotation.id == annotation_id:
                annotation.check = check

        await write(filename=filename, pages=pages)
        return {'detail': f'Annotation "{annotation_id}" of page "{page_id}" {"checked" if check else "unchecked"}'}

    @mcp.tool(name='add_annotation')
    async def _(
            page_id: str,
            text: str,
            check: bool = False
        ) -> Annotation | dict[str, str]:
        """Agrega una anotacion"""
        pages = await read(filename=filename)
        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}
        annotation = Annotation(text=text, check=check)
        page.annotations.append(annotation)
        await write(filename=filename, pages=pages)
        return annotation

    @mcp.tool(name='get_annotation')
    async def _(
            page_id: str,
            annotation_id: str
        ) -> Annotation | dict[str, str]:
        """Devuelve una anotacion de una pagina"""
        pages = await read(filename=filename)
        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}

        annotation: Annotation | None = None
        for e in page.annotations:
            if e.id == annotation_id:
                annotation = e
        
        if not annotation:
            return {'error': f'Annotation "{annotation_id}" not found in page "{page_id}"'}

        return annotation

    @mcp.tool(name='update_annotation')
    async def _(
            page_id: str,
            annotation_id: str,
            text: str,
            check: bool
        ) -> Annotation | dict[str, str]:
        """Actualiza una anotacion de una pagina"""
        pages = await read(filename=filename)
        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}

        annotation: Annotation | None = None
        for e in page.annotations:
            if e.id == annotation_id:
                annotation = e
        
        if not annotation:
            return {'error': f'Annotation "{annotation_id}" not found in page "{page_id}"'}
        annotation.text = text
        annotation.check = check
        await write(filename=filename, pages=pages)
        return annotation

    @mcp.tool(name='delete_annotation')
    async def _(
            page_id: str,
            annotation_id: str
        ) -> Annotation | dict[str, str]:
        """Elimina una anotacion de una pagina"""
        pages = await read(filename=filename)
        page: Page | None = None
        for e in pages:
            if e.id == page_id:
                page = e
    
        if not page:
            return {'error': f'Page "{page_id}" not found'}

        page.annotations = [
            annotation
            for annotation in page.annotations
            if annotation.id != annotation_id
        ]
        
        await write(filename=filename, pages=pages)
        return {'detail': f'Annotation "{annotation_id}" of page "{page_id}" deleted'}

    return mcp.run_sse_async() if transport == 'sse' else mcp.run_stdio_async()

