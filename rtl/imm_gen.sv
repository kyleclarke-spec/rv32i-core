// S-type instructions are store instructions that store information
// in a regsiter, but never make a write

// I-type instructions are immediate instructions that are used for register
// immediate arithmetic/logical operations

// I-type uses one destination register (rd) and one source register(rs1)
// S-Type uses two source registers (rs1, rs2) and no destination register

// The control unit reads the opcode, and tells imm_gen through the imm_type input
// Inside, imm_gen is just a case.

// imm_gen.sv
// The immediate generator dissects an instruction's immediate bits and then joins
// them together, sign extends them into a 32 bit value, and sends it to the ALU

module imm_gen
    import rv32i_pkg::*;
(
    input logic [31:0] instr,
    input imm_type_t imm_type,

    output logic [31:0] imm
);

    always_comb begin
        case(imm_type)
            IMM_I: imm = {{20{instr[31]}}, instr[31:20]};
            IMM_S: imm = {{20{instr[31]}}, instr[31:25], instr[11:7]};
            IMM_U: imm = {instr[31:12], 12'b0};
            IMM_B: imm = {{19{instr[31]}}, instr[31], instr[7], instr[30:25], instr[11:8], 1'b0};
            IMM_J: imm = {{11{instr[31]}}, instr[31], instr[19:12], instr[20], instr[30:21], 1'b0};
            default: imm = 32'b0;
        endcase
    end
endmodule




