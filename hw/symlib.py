"""KiCad symbol library helper: extract/flatten symbol s-expr + pin geometry."""
import re, os
LIBDIR='/usr/share/kicad/symbols'
_cache={}
def _text(lib):
    if lib not in _cache: _cache[lib]=open(os.path.join(LIBDIR,lib+'.kicad_sym')).read()
    return _cache[lib]
def _block(t,start):
    d=0;i=start
    while True:
        c=t[i]
        if c=='"':
            i+=1
            while t[i]!='"':
                if t[i]=='\\': i+=1
                i+=1
        elif c=='(': d+=1
        elif c==')':
            d-=1
            if d==0: return t[start:i+1]
        i+=1
def raw(lib,name):
    t=_text(lib); m=re.search(r'\n\t\(symbol "%s"\n'%re.escape(name),t)
    if not m: raise KeyError(name)
    return _block(t,m.start()+2)
def flat(lib,name):
    """Return symbol s-expr named lib:name with extends resolved."""
    b=raw(lib,name)
    m=re.search(r'\(extends "([^"]+)"\)',b)
    if m:
        base=flat(lib,m.group(1))
        bname=m.group(1)
        # take child's properties, base's units
        props=re.findall(r'\n\t\t\(property [\s\S]*?\n\t\t\)',b)
        units=re.findall(r'\n\t\t\(symbol "%s_[\s\S]*?\n\t\t\)'%re.escape(bname),base)
        hdr=re.match(r'\(symbol "[^"]+"([\s\S]*?)\n\t\t\(property',base).group(1)
        body='(symbol "%s:%s"%s'%(lib,name,hdr)+''.join(props)
        for u in units:
            body+=u.replace('"%s_'%bname,'"%s_'%name)
        return body+'\n\t)'
    b=b.replace('(symbol "%s"'%name,'(symbol "%s:%s"'%(lib,name),1)
    return b
def pins(lib,name):
    b=flat(lib,name)
    out={}
    for m in re.finditer(r'\(symbol "[^"]*_(\d+)_(\d+)"',b):
        pass
    # iterate unit blocks
    for um in re.finditer(r'\(symbol "[^":]*_(\d+)_(\d+)"',b):
        unit=int(um.group(1)); blk=_block(b,um.start())
        for pm in re.finditer(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length ([\d.]+)\)[\s\S]*?\(name "([^"]*)"[\s\S]*?\(number "([^"]*)"',blk):
            out[pm.group(7)]=dict(type=pm.group(1),x=float(pm.group(2)),y=float(pm.group(3)),a=int(pm.group(4)),name=pm.group(6),unit=unit)
    return out
