"""Portable deterministic crop policy. Extra evidence only, never substitutes the full frame."""
def regions(width:int,height:int):
    if type(width) is not int or type(height) is not int or not (1<=width<=32768 and 1<=height<=32768):
        raise ValueError('dimensions')
    short,long=min(width,height),max(width,height)
    if short<96 or long<2*short:return []
    extent=max(short,(long+1)//2)
    starts=sorted({0,(long-extent)//2,long-extent})
    return [(x,0,extent,height) if width>height else (0,x,width,extent) for x in starts]
