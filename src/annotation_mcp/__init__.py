from argparse import ArgumentParser
from asyncio import run
from .server import serve


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument('-f', '--filename', default=None)
    parser.add_argument('-t', '--transport', choices=('stdio', 'sse'))
    args = parser.parse_args()
    run(serve(filename=args.filename, transport=args.transport))

if __name__ == '__main__':
    main()
