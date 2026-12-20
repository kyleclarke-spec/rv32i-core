# riscv_encode.py
# A tiny RV32I "assembler" in Python. Each function returns the 32-bit
# machine-code word for one instruction, so tests can build real instructions.

OPCODES = {
    "LUI": 0b0110111, "AUIPC": 0b0010111, "JAL": 0b1101111,
    "JALR": 0b1100111, "BRANCH": 0b1100011, "LOAD": 0b0000011,
    "STORE": 0b0100011, "OP_IMM": 0b0010011, "OP": 0b0110011,
}

def _bits(value, hi, lo):
    """Return bits [hi:lo] of value, shifted down to bit 0"""
    return (value >> lo) & ((1 << (hi - lo + 1)) - 1)

# ----------One function per instruction format --------

def r_type(funct7, rs2, rs1, funct3, rd, opcode):
    return ((funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode)

def i_type(imm, rs1, funct3, rd, opcode):
    return ((_bits(imm, 11, 0) << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode)

def s_type(imm, rs2, rs1, funct3, opcode):
    return ((_bits(imm, 11, 5) << 25) | (_bits(imm, 4, 0) << 7) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | opcode)

def b_type(imm, rs2, rs1, funct3, opcode):
    return ((_bits(imm, 12, 12) << 31) | (_bits(imm, 10, 5) << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (_bits(imm, 4, 1) << 8) | (_bits(imm, 11, 11) << 7) | opcode)

def u_type(imm, rd , opcode):
    return (_bits(imm, 31, 12) << 12) | (rd << 7) | opcode

def j_type(imm, rd, opcode):
    return ((_bits(imm, 20, 20) << 31) | (_bits(imm, 10, 1) << 21) | (_bits(imm, 11, 11) << 20) | (_bits(imm, 19, 12) << 12) | (rd << 7) | opcode)


# Register-register math (R-type)
def add(rd, rs1, rs2): return r_type(0b0000000, rs2, rs1, 0b000, rd, OPCODES["OP"])
def sub(rd, rs1, rs2):  return r_type(0b0100000, rs2, rs1, 0b000, rd, OPCODES["OP"])
def sll(rd, rs1, rs2):  return r_type(0b0000000, rs2, rs1, 0b001, rd, OPCODES["OP"])
def slt(rd, rs1, rs2):  return r_type(0b0000000, rs2, rs1, 0b010, rd, OPCODES["OP"])
def sltu(rd, rs1, rs2): return r_type(0b0000000, rs2, rs1, 0b011, rd, OPCODES["OP"])
def xor(rd, rs1, rs2):  return r_type(0b0000000, rs2, rs1, 0b100, rd, OPCODES["OP"])
def srl(rd, rs1, rs2):  return r_type(0b0000000, rs2, rs1, 0b101, rd, OPCODES["OP"])
def sra(rd, rs1, rs2):  return r_type(0b0100000, rs2, rs1, 0b101, rd, OPCODES["OP"])
def or_(rd, rs1, rs2):  return r_type(0b0000000, rs2, rs1, 0b110, rd, OPCODES["OP"])
def and_(rd, rs1, rs2): return r_type(0b0000000, rs2, rs1, 0b111, rd, OPCODES["OP"])

# Immediate math (I-type)
def addi(rd, rs1, imm):  return i_type(imm, rs1, 0b000, rd, OPCODES["OP_IMM"])
def slti(rd, rs1, imm):  return i_type(imm, rs1, 0b010, rd, OPCODES["OP_IMM"])
def sltiu(rd, rs1, imm): return i_type(imm, rs1, 0b011, rd, OPCODES["OP_IMM"])
def xori(rd, rs1, imm):  return i_type(imm, rs1, 0b100, rd, OPCODES["OP_IMM"])
def ori(rd, rs1, imm):   return i_type(imm, rs1, 0b110, rd, OPCODES["OP_IMM"])
def andi(rd, rs1, imm):  return i_type(imm, rs1, 0b111, rd, OPCODES["OP_IMM"])
def slli(rd, rs1, sh):   return i_type(sh, rs1, 0b001, rd, OPCODES["OP_IMM"])
def srli(rd, rs1, sh):   return i_type(sh, rs1, 0b101, rd, OPCODES["OP_IMM"])
def srai(rd, rs1, sh):   return i_type(0x400 | sh, rs1, 0b101, rd, OPCODES["OP_IMM"])

# Loads (I-type)
def lb(rd, rs1, imm):  return i_type(imm, rs1, 0b000, rd, OPCODES["LOAD"])
def lh(rd, rs1, imm):  return i_type(imm, rs1, 0b001, rd, OPCODES["LOAD"])
def lw(rd, rs1, imm):  return i_type(imm, rs1, 0b010, rd, OPCODES["LOAD"])
def lbu(rd, rs1, imm): return i_type(imm, rs1, 0b100, rd, OPCODES["LOAD"])
def lhu(rd, rs1, imm): return i_type(imm, rs1, 0b101, rd, OPCODES["LOAD"])

# Stores (S-type)
def sb(rs2, rs1, imm): return s_type(imm, rs2, rs1, 0b000, OPCODES["STORE"])
def sh(rs2, rs1, imm): return s_type(imm, rs2, rs1, 0b001, OPCODES["STORE"])
def sw(rs2, rs1, imm): return s_type(imm, rs2, rs1, 0b010, OPCODES["STORE"])

# Branches (B-type)
def beq(rs1, rs2, imm):  return b_type(imm, rs2, rs1, 0b000, OPCODES["BRANCH"])
def bne(rs1, rs2, imm):  return b_type(imm, rs2, rs1, 0b001, OPCODES["BRANCH"])
def blt(rs1, rs2, imm):  return b_type(imm, rs2, rs1, 0b100, OPCODES["BRANCH"])
def bge(rs1, rs2, imm):  return b_type(imm, rs2, rs1, 0b101, OPCODES["BRANCH"])
def bltu(rs1, rs2, imm): return b_type(imm, rs2, rs1, 0b110, OPCODES["BRANCH"])
def bgeu(rs1, rs2, imm): return b_type(imm, rs2, rs1, 0b111, OPCODES["BRANCH"])

# Upper immediates and jumps
def lui(rd, imm):       return u_type(imm, rd, OPCODES["LUI"])
def auipc(rd, imm):     return u_type(imm, rd, OPCODES["AUIPC"])
def jal(rd, imm):       return j_type(imm, rd, OPCODES["JAL"])
def jalr(rd, rs1, imm): return i_type(imm, rs1, 0b000, rd, OPCODES["JALR"])

