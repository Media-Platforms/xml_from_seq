import re
from collections.abc import Sequence
from functools import partial
from xml.sax.saxutils import escape, quoteattr

# Illegal in XML 1.0 text (https://www.w3.org/TR/xml/#charsets). Surrogates in a str are lone
# code units; valid pairs decode to a single code point before they reach this library.
XML_10_INVALID = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]')

# Backward-compatible name used in earlier releases.
XML_INVALID_CHARS = XML_10_INVALID

INLINE = object()
CDATA = object()


def XML(*seq, indent=0, cr=True):
    e = partial(element_or_text, i=indent, cr=cr)
    return ''.join(filter(None, map(e, seq)))


def XMLdecl(**attrs):
    version = attrs.pop('version', '1.0')
    parts = (
        '<?xml',
        attributes({'version': version}),
        attributes(attrs),
        '?>\n',
    )
    return ''.join(parts)


def start_tag(tag_name, attrs=None):
    parts = '<', tag_name, attributes(attrs), '>'
    return ''.join(filter(None, parts))


def end_tag(tag_name):
    parts = '</', tag_name, '>'
    return ''.join(parts)


def element_or_text(x, i=0, cr=True):
    if x is False or x is None:
        return ''
    t = '\n' if cr else ''
    if is_seq(x):
        return element(*x, i=i) + t
    return ('\t' * i) + escape(xml_text(str(x))) + t


def element(tag_name, *content, i=0):
    if is_seq(tag_name):
        return tag_name[0]

    if content and isinstance(content[0], dict):
        attrs, *content = content
    else:
        attrs = None

    cdata = False
    if tag_name is CDATA:
        tag_name = '![CDATA['
        cdata = True

    inline = False
    if content and content[0] is INLINE:
        content = content[1:]
        inline = True

    if not tag_name:
        return XML(*content, indent=i, cr=False)

    parts = ['\t' * i, '<', tag_name, attributes(attrs)]
    if inline:
        parts.extend(
            ('>', XML(*content, indent=0, cr=False), f'</{tag_name}>')
        )
    elif cdata:
        cdata_parts = map(xml_text, content)
        parts.extend((*cdata_parts, ']]>'))
    elif content:
        inner = XML(*content, indent=i + 1)
        parts.extend(('>\n', inner, '\t' * i, f'</{tag_name}>'))
    else:
        parts.append('/>')

    return ''.join(parts)


def attributes(attrs):
    if not attrs:
        return ''

    html = ['']
    for name, value in attrs.items():
        if value is not None:
            html.append(name + '=' + quoteattr(xml_text(str(value))))

    return ' '.join(html)


def is_seq(x):
    return isinstance(x, Sequence) and not isinstance(x, str)


def xml_text(value):
    """Remove characters that are not legal in XML 1.0 text or attribute values."""
    if isinstance(value, str):
        return XML_10_INVALID.sub('', value)
    return value
