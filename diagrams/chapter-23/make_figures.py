from pathlib import Path
from xml.sax.saxutils import escape
P=Path(__file__).parent

def make(num,title,labels,note):
    w=1120; h=340
    x0=38; boxw=190; gap=24; top=100
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="340" viewBox="0 0 1120 340">',
       '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#1c342e"/></marker></defs>',
       '<rect width="1120" height="340" fill="#fff"/>',f'<text x="35" y="48" font-size="24" font-family="Arial" fill="#123C32" font-weight="bold">{escape(title)}</text>']
    for j,(heading,body) in enumerate(labels):
        x=x0+j*(boxw+gap)
        s.append(f'<rect x="{x}" y="{top}" width="{boxw}" height="112" rx="8" stroke="#294a40" stroke-width="2" fill="#f5f3ed"/>')
        s.append(f'<text x="{x+boxw/2}" y="{top+38}" text-anchor="middle" font-family="Arial" font-weight="bold" font-size="15" fill="#123C32">{escape(heading)}</text>')
        s.append(f'<text x="{x+boxw/2}" y="{top+69}" text-anchor="middle" font-family="Arial" font-size="12" fill="#18212b">{escape(body)}</text>')
        if j<len(labels)-1:s.append(f'<line x1="{x+boxw}" y1="{top+56}" x2="{x+boxw+gap-4}" y2="{top+56}" stroke="#294a40" stroke-width="2" marker-end="url(#a)"/>')
    s.append(f'<text x="35" y="279" font-family="Arial" font-size="15" fill="#18212b">{escape(note)}</text>')
    s.append('</svg>')
    (P/f'figure-23-0{num}.svg').write_text('\n'.join(s))
make(1,'AI explanation versus verifiable source records', [('Original logs','14 source records'),('Scoped retrieval','Identities & coverage'),('AI claims','8 actual assertions'),('Claim audit','Return to source'),('Reviewed findings','Qualified outcomes')], 'The audit reopens original records; the generated summary is not evidence.')
make(2,'Untrusted text must not become operational authority', [('Client field','Lower-trust data'),('Application log','Recorded as data'),('AI context','Data, not instruction'),('Claim review','Trust-boundary check'),('Action control','Independent approval')], 'The AI may read the field; it may not treat the field as an authorized command.')
