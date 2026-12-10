import unittest
from xml.etree import ElementTree

from xml_from_seq import CDATA, INLINE, XML, XMLdecl, end_tag, start_tag, xml_text


class XMLTests(unittest.TestCase):

    def test_XML(self):
        s = ['a', {'b': 123, 'c': None}, 1 == 2 and 'omit this', [None, ['d', INLINE, 'e']]]
        assert XML(s) == '<a b="123">\n\t<d>e</d>\n</a>\n'

    def test_CDATA(self):
        s = ['a', [CDATA, '<p>this is a paragraph of unescaped HTML</p>']]
        assert XML(s) == '<a>\n\t<![CDATA[<p>this is a paragraph of unescaped HTML</p>]]>\n</a>\n'

    def test_start_tag(self):
        assert start_tag('foo', {'bar': 123}) == '<foo bar="123">'

    def test_end_tag(self):
        assert end_tag('foo') == '</foo>'

    def test_XMLdecl(self):
        x = XMLdecl(xmlns='http://example.com/foo.xml')
        assert x == '<?xml version="1.0" xmlns="http://example.com/foo.xml"?>\n'

    def test_zero_value(self):
        b = ['duration', INLINE, 0]
        assert XML(b) == '<duration>0</duration>\n'

    def test_xml_text_strips_invalid_chars(self):
        assert xml_text('a\x00b\x02c\x08d\x0be\x0cf\x0eg\x1fh\ufffei\uffffj\ud800k') == (
            'abcdefghijk'
        )

    def test_xml_text_keeps_valid_chars(self):
        text = 'tab\there\nnew\rline & <x> ’ é 東京 \U0001F600'
        assert xml_text(text) == text

    def test_xml_text_passes_non_strings_through(self):
        assert xml_text(90) == 90
        assert xml_text(None) is None

    def test_invalid_chars_removed_from_element_text(self):
        doc = XML(['item', INLINE, 'Her father\x02s career'])
        root = ElementTree.fromstring(doc.encode('utf-8'))
        assert root.text == 'Her fathers career'

    def test_invalid_chars_removed_from_attributes(self):
        doc = XML(['item', {'title': 'Ice\x00 Spice\x1f'}])
        root = ElementTree.fromstring(doc.encode('utf-8'))
        assert root.get('title') == 'Ice Spice'

    def test_valid_text_and_escaping_preserved(self):
        title = 'Tom & Jerry <live> at the Café — 東京'
        doc = XML(['video:title', INLINE, title])
        root = ElementTree.fromstring(
            f'<wrapper xmlns:video="http://example.com/video">{doc.strip()}</wrapper>'.encode(
                'utf-8'
            )
        )
        tag = root.find('{http://example.com/video}title')
        assert tag is not None
        assert tag.text == title

    def test_whitespace_controls_preserved_in_text(self):
        text = 'line one\nline two\ttabbed\rreturn'
        doc = XML(['body', INLINE, text])
        root = ElementTree.fromstring(doc.encode('utf-8'))
        assert root.text == text.replace('\r', '\n')

    def test_cdata_strips_invalid_chars(self):
        doc = XML(['a', [CDATA, 'x\x02y']])
        assert '\x02' not in doc
        root = ElementTree.fromstring(doc.encode('utf-8'))
        assert root.text == '\n\txy\n'


if __name__ == '__main__':
    unittest.main()
