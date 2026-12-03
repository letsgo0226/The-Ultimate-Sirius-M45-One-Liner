"""Bijective little-endian base-256 length-ordered Gödel coding."""
def encode(data):
    if type(data) is not bytes:raise ValueError("bytes required")
    return 1+((1<<(8*len(data)))-1)//255+int.from_bytes(data,"little")
def decode(n):
    if type(n) is not int or n<1:raise ValueError("positive integer required")
    x=n-1; k=(x.bit_length()+7)//8
    offset=lambda m:((1<<(8*m))-1)//255
    if x<offset(k):k-=1
    return (x-offset(k)).to_bytes(k,"little")
