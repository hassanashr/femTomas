# Program 2: Loop / Mispred Exercise
# Count down 3 to 0 using immediate subtraction or reg subtraction
# Load 5 into R5, decrement till 0
# We don't have Load Imm directly, so read from mem or add offsets
ADD R5, R0, R0       # R5 = 0
LOAD R5, 0(R0)       # Memory[0] should be 3
LOAD R6, 1(R0)       # Memory[1] should be 1 (our decrementer)

LOOP: 
SUB R5, R5, R6
BEQ R5, R0, END
BEQ R0, R0, LOOP     # forced loop back
END: RET
