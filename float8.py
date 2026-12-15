
EXPONENT_BIAS = 4
MAX_EXPONENT = 3     
MIN_EXPONENT = -4    
MANTISSA_BITS = 4


def decode(byte):
    sign = (byte >> 7) & 1
    exponent = ((byte >> 4) & 0b111) - EXPONENT_BIAS
    mantissa = byte & 0b1111
    return sign, exponent, mantissa


def encode(sign, exponent, mantissa):
    return (sign << 7) | ((exponent + EXPONENT_BIAS) << 4) | (mantissa & 0b1111)


def add(a, b):
    sign_a, exp_a, man_a = decode(a)
    sign_b, exp_b, man_b = decode(b)

   
    base_exp = min(exp_a, exp_b)
    value_a = man_a << (exp_a - base_exp)
    value_b = man_b << (exp_b - base_exp)
    if sign_a:
        value_a = -value_a
    if sign_b:
        value_b = -value_b

    total = value_a + value_b
    if total == 0:
        return 0x00, False

    sign = 1 if total < 0 else 0
    magnitude = -total if total < 0 else total

   
    length = magnitude.bit_length()
    if length >= MANTISSA_BITS:
        shift = length - MANTISSA_BITS
        mantissa = magnitude >> shift          
        exponent = base_exp + shift
    else:
        shift = MANTISSA_BITS - length
        mantissa = magnitude << shift
        exponent = base_exp - shift

    if exponent > MAX_EXPONENT:
        return 0x00, True                      
    if exponent < MIN_EXPONENT:
        return 0x00, False                     
    return encode(sign, exponent, mantissa), False


def to_float(byte):
    sign, exponent, mantissa = decode(byte)
    value = (mantissa / 16) * (2.0 ** exponent)
    if sign and value != 0:
        value = -value
    return value
