'''Command line front end for the paragraph wrapper.'''

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from wrapdoc import WrapError, wrap_text

EXIT_OK = 0
EXIT_CHANGED = 1
EXIT_USAGE = 2


def build_parser():
    parser = argparse.ArgumentParser(
        prog='wrapdoc',
        description='Wrap prose to a target width while preserving code blocks.',
    )
    parser.add_argument('paths', nargs='+', metavar='PATH', help='file to wrap, or - for stdin')
    parser.add_argument('-w', '--width', type=int, default=88, help='target column width (default: 88)')
    parser.add_argument('-i', '--in-place', action='store_true', help='rewrite files instead of printing')
    parser.add_argument('-c', '--check', action='store_true', help='exit 1 when a file would change')
    parser.add_argument('--report-long', action='store_true', help='count overlong lines on stderr')
    return parser


def _read(path):
    if path == '-':
        return sys.stdin.read(), '<stdin>'
    return Path(path).read_text(encoding='utf-8'), path


def process(path, args, out):
    source, name = _read(path)
    result = wrap_text(source, args.width)
    if args.report_long:
        print('%s: %d line(s) over %d' % (name, result.long_lines, args.width), file=sys.stderr)
    if args.check:
        if result.changed:
            print('%s: would rewrap' % name, file=sys.stderr)
            return EXIT_CHANGED
        return EXIT_OK
    if args.in_place:
        if path == '-':
            raise WrapError('cannot use --in-place with stdin')
        if result.changed:
            Path(path).write_text(result.text, encoding='utf-8')
        return EXIT_OK
    out.write(result.text)
    if not result.text.endswith('\n'):
        out.write('\n')
    return EXIT_OK


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.width < 1:
        parser.error('--width must be at least 1')
    status = EXIT_OK
    try:
        for path in args.paths:
            status = max(status, process(path, args, sys.stdout))
    except (OSError, WrapError) as exc:
        print('wrapdoc: %s' % exc, file=sys.stderr)
        return EXIT_USAGE
    return status


if __name__ == '__main__':
    raise SystemExit(main())
