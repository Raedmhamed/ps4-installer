TARGET = payload
CC = clang
LD = ld.lld
OBJCOPY = llvm-objcopy

PS5_SDK ?= $(HOME)/ps5-sdk
INCLUDES = -I$(PS5_SDK)/include -I$(PS5_SDK)/include/ps5 -Iinclude

CFLAGS = -target x86_64-scei-ps5 -fPIC -nostdlib -nostdinc \
         -fno-builtin -fno-stack-protector -fno-exceptions -fno-rtti \
         -O2 -Wall -Wextra -ffunction-sections -fdata-sections \
         $(INCLUDES)

LDFLAGS = -nostdlib -Wl,--gc-sections -Wl,--no-undefined \
          -Wl,-T,linker.ld -L$(PS5_SDK)/lib

OBJS = payload.o

all: $(TARGET).bin

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

$(TARGET).elf: $(OBJS) linker.ld
	$(LD) $(LDFLAGS) $(OBJS) -o $@

$(TARGET).bin: $(TARGET).elf
	$(OBJCOPY) -O binary --only-section=.text --only-section=.data --only-section=.rodata --only-section=.payload_header $< $@
	@echo "Built $(TARGET).bin ($(shell stat -c%s $@) bytes)"

clean:
	rm -f *.o *.elf *.bin

.PHONY: all clean