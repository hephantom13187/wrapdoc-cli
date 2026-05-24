'''Wrap prose to a fixed width and leave code blocks alone.

Fenced blocks (three backticks or three tildes) and lines indented by four
spaces are copied through unchanged. Everything else is re-flowed with a
greedy line filler, so a second run changes nothing.
'''

from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = ['WrapError', 'Wrapped', 'wrap_text', 'wrap_paragraph', 'count_lines_over']

FENCE_RE = re.compile(r'^ {0,3}(`{3,}|~{3,})')
HEADING_RE = re.compile(r'^ {0,3}#{1,6} ')
LIST_RE = re.compile(r'^( *)([-*+]|\d{1,9}[.)]) +(.*)$')
INDENTED_RE = re.compile(r'^(?: {4,}|\t)')


class WrapError(ValueError):
    '''Raised when the requested width or the input cannot be handled.'''


@dataclass(frozen=True)
class Wrapped:
    '''Outcome of one wrap pass.'''

    text: str
    changed: bool
    long_lines: int


def wrap_words(words, width):
    '''Fill lines greedily from a list of words.'''
    lines = []
    current = ''
    for word in words:
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= width:
            current = current + ' ' + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def wrap_paragraph(text, width=88):
    '''Wrap a single paragraph and return the resulting lines.'''
    if width < 1:
        raise WrapError('width must be at least 1')
    words = text.split()
    if not words:
        return []
    return wrap_words(words, width)


def _render_list(match, width):
    indent, marker, body = match.groups()
    prefix = indent + marker + ' '
    parts = wrap_words(body.split(), max(width - len(prefix), 1))
    if not parts:
        return [indent + marker]
    hang = ' ' * len(prefix)
    rendered = [prefix + parts[0]]
    rendered.extend(hang + part for part in parts[1:])
    return rendered


def _render_text(lines, width):
    out = []
    buffer = []

    def flush():
        if not buffer:
            return
        words = ' '.join(buffer).split()
        out.extend(wrap_words(words, width))
        buffer.clear()

    for line in lines:
        if INDENTED_RE.match(line) or HEADING_RE.match(line):
            flush()
            out.append(line.rstrip())
            continue
        match = LIST_RE.match(line)
        if match:
            flush()
            out.extend(_render_list(match, width))
            continue
        buffer.append(line.strip())
    flush()
    return out


def _iter_blocks(lines):
    block = []
    fence = None
    for line in lines:
        fence_match = FENCE_RE.match(line)
        if fence is not None:
            block.append(line)
            if fence_match and fence_match.group(1)[0] == fence[0] and len(fence_match.group(1)) >= len(fence):
                yield 'code', block
                block = []
                fence = None
            continue
        if fence_match:
            if block:
                yield 'text', block
                block = []
            fence = fence_match.group(1)
            block.append(line)
            continue
        if not line.strip():
            if block:
                yield 'text', block
                block = []
            yield 'blank', [line]
            continue
        block.append(line)
    if block:
        yield ('code' if fence else 'text'), block


def wrap_text(text, width=88):
    '''Wrap a whole document and report what changed.'''
    if width < 1:
        raise WrapError('width must be at least 1')
    normalized = text.replace('\r\n', '\n').replace('\r', '\n')
    out = []
    for kind, block in _iter_blocks(normalized.split('\n')):
        if kind == 'blank':
            out.append('')
        elif kind == 'code':
            out.extend(block)
        else:
            out.extend(_render_text(block, width))
    wrapped = '\n'.join(out)
    return Wrapped(wrapped, wrapped != text, count_lines_over(wrapped, width))


def count_lines_over(text, width):
    '''Count prose lines wider than width, skipping fenced blocks.'''
    total = 0
    fence = None
    for line in text.split('\n'):
        match = FENCE_RE.match(line)
        if fence is not None:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                fence = None
            continue
        if match:
            fence = match.group(1)
            continue
        if len(line) > width:
            total += 1
    return total
