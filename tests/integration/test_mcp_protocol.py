"""Exercise the actual stdio tool boundary, not only its helper functions."""
import asyncio
from pathlib import Path
import sys

import pytest

pytest.importorskip('mcp')
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]


def test_stdio_pack_tools():
    async def exercise():
        params = StdioServerParameters(command=sys.executable, args=[
            '-c', 'from ontology_starterkit.mcp_server import serve; import sys; serve(sys.argv[1])',
            str(ROOT / 'examples'),
        ])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert {t.name for t in tools.tools} == {'list_packs', 'validate', 'query'}
                result = await session.call_tool('validate', {'pack_path': 'hello-ontology'})
                assert not result.isError
                assert result.structuredContent['conforms'] is True
                result = await session.call_tool('query', {'pack_path': 'hello-ontology', 'query_id': 'manager'})
                assert not result.isError
                assert result.structuredContent['rows']
                result = await session.call_tool('query', {'pack_path': 'hello-ontology', 'query_id': 'manager', 'max_bytes': 1})
                assert result.isError
                result = await session.call_tool('query', {'pack_path': 'hello-ontology', 'query_id': 'does-not-exist'})
                assert result.isError
                result = await session.call_tool('query', {'pack_path': 'hello-ontology', 'query_id': 'manager', 'timeout_seconds': 0.000001})
                assert result.isError
                result = await session.call_tool('query', {'pack_path': 'hello-ontology', 'query_id': 'manager', 'max_rows': 'many'})
                assert result.isError
                result = await session.call_tool('validate', {'pack_path': '/tmp'})
                assert result.isError
    asyncio.run(asyncio.wait_for(exercise(), timeout=20))


def test_stdio_symlink_escape_is_rejected(tmp_path):
    link = tmp_path / 'escape'
    link.symlink_to(ROOT / 'examples' / 'hello-ontology', target_is_directory=True)

    async def exercise():
        params = StdioServerParameters(command=sys.executable, args=[
            '-c', 'from ontology_starterkit.mcp_server import serve; import sys; serve(sys.argv[1])',
            str(tmp_path),
        ])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool('validate', {'pack_path': 'escape'})
                assert result.isError

    asyncio.run(asyncio.wait_for(exercise(), timeout=20))


def test_serve_command_exposes_only_the_chosen_pack():
    async def exercise():
        params = StdioServerParameters(command=sys.executable, args=[
            '-m', 'ontology_starterkit', 'serve', str(ROOT / 'examples' / 'hello-ontology'),
        ])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                assert all(tool.description for tool in (await session.list_tools()).tools)
                listed = (await session.call_tool('list_packs', {})).structuredContent['result']
                assert {item['pack'] for item in listed} == {'hello-ontology'}
                assert 'Who manages the team working on Alpha?' in {item['question'] for item in listed}
                result = await session.call_tool('query', {'pack_path': 'hello-ontology', 'query_id': 'manager'})
                assert result.structuredContent['rows'][0]['personName'] == 'Maya Chen'
                sibling = await session.call_tool('query', {'pack_path': 'business-projects', 'query_id': 'owner'})
                assert sibling.isError

    asyncio.run(asyncio.wait_for(exercise(), timeout=20))


def test_serve_accepts_a_pack_id_that_differs_from_its_directory(tmp_path):
    from ontology_starterkit.scaffold import create_pack

    create_pack(tmp_path / 'My Services')

    async def exercise():
        params = StdioServerParameters(command=sys.executable, args=['-m', 'ontology_starterkit', 'serve', str(tmp_path)])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool('query', {'pack_path': 'my-services', 'query_id': 'by-owner'})
                assert not result.isError
                assert len(result.structuredContent['rows']) == 2

    asyncio.run(asyncio.wait_for(exercise(), timeout=20))


def test_agent_can_fill_in_an_input_and_read_the_evidence():
    async def exercise():
        params = StdioServerParameters(command=sys.executable, args=[
            '-m', 'ontology_starterkit', 'serve', str(ROOT / 'examples' / 'hello-ontology'),
        ])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listed = (await session.call_tool('list_packs', {})).structuredContent['result']
                question = next(item for item in listed if item['query'] == 'project-manager')
                assert question['inputs'][0]['name'] == 'project'
                call = {'pack_path': question['pack'], 'query_id': question['query']}
                given = {'project': question['inputs'][0]['example']}
                answer = (await session.call_tool('query', {**call, 'inputs': given})).structuredContent
                assert answer['rows'][0]['personName'] == 'Maya Chen'
                assert len(answer['evidence'][0]) == 5
                assert answer['sources']
                unknown = (await session.call_tool('query', {**call, 'inputs': {'project': 'Beta'}})).structuredContent
                assert unknown['rows'] == []
                assert 'does not contain' in unknown['notes'][0]
                missing = await session.call_tool('query', call)
                assert missing.isError
                assert 'needs inputs: project' in missing.content[0].text

    asyncio.run(asyncio.wait_for(exercise(), timeout=20))
