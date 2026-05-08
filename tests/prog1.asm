# femTomas assembly syntax
# Program 1: All Instructions Exercise
# Note R0=0 internally by standard RISC defaults, so ADD R5 R0 R0 gives 0.
LOAD R2, 0(R0)      # load 100 
LOAD R3, 1(R0)      # load 200
ADD R4, R2, R3      # 300
STORE R4, 2(R0)     # write 300
SUB R5, R3, R2      # 100
AND R6, R3, R5      # 200 & 100 -> bitwise
MUL R7, R2, R5      # 10000
CALL MY_FUNC
BEQ R0, R0, END     # Infinite jump out, bypassing the subroutine logic normally
MY_FUNC:
RET
END:
ADD R2, R0, R0
