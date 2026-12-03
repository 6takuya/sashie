import sys,re
from fontTools.ttLib import TTCollection, TTFont, newTable
from fontTools.subset import Subsetter, Options
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
src,fontdir,outdir=sys.argv[1:4]
text=open(src,encoding='utf-8').read()
chars=set(re.sub(r'<[^>]+>','',text))|set("0123456789０１２３４５６７８９.・（）「」、。！？：ー―")|set(chr(c) for c in range(0x20,0x7f))
for w in ['Regular','Bold']:
    c=TTCollection(f'{fontdir}/NotoSansCJK-{w}.ttc')
    f=[x for x in c.fonts if 'JP' in x['name'].getDebugName(4)][0]
    o=Options();o.layout_features=['*'];o.name_IDs=['*']
    s=Subsetter(o);s.populate(text=''.join(chars));s.subset(f)
    gs=f.getGlyphSet();order=f.getGlyphOrder();glyf={}
    for g in order:
        p=TTGlyphPen(gs);gs[g].draw(Cu2QuPen(p,1.0,reverse_direction=True));glyf[g]=p.glyph()
    del f['CFF ']
    t=newTable('glyf');t.glyphOrder=order;t.glyphs=glyf;f['glyf']=t
    l=newTable('loca');f['loca']=l
    f['maxp']=newTable('maxp');m=f['maxp'];m.tableVersion=0x00010000
    for k in ['maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements']:setattr(m,k,0)
    m.maxZones=1;m.numGlyphs=len(order)
    f['head'].indexToLocFormat=0;f['head'].glyphDataFormat=0
    f.sfntVersion='\x00\x01\x00\x00'
    nm=f['name']
    for r in nm.names:
        if r.nameID in (1,16,4,6): r.string={1:f'DocJP',16:'DocJP',4:f'DocJP {w}',6:f'DocJP-{w}'}[r.nameID]
    f.save(f'{outdir}/DocJP-{w}.ttf');print('saved',w,len(order))
