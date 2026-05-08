# Program 3: Cache / Load Hazards
LOAD R1, 0(R0)      # Value 10
ADD R2, R1, R1      # wait on R1 -> 20
SUB R3, R2, R1      # wait on R2 -> 10 (RAW chain)
STORE R3, 5(R0)     # wait on R3 and addr
LOAD R4, 5(R0)      # load store hazard test -> wait till STORE resolves address and data!
ADD R5, R4, R4      # end
