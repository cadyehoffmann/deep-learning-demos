"""Read prose plus accessible math fallback text rather than invisible glyph boxes."""
READ="""node=>{const read=n=>n.nodeType===Node.TEXT_NODE?n.textContent:n.dataset?.mathFallback??[...n.childNodes].map(read).join('');return read(node)}"""
def text(locator):return locator.evaluate(READ)
def texts(locator):return locator.evaluate_all('(es)=>es.map('+READ+')')
