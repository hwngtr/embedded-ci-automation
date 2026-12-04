CC ?= gcc
FW_VERSION ?= dev
CFLAGS ?= -Wall -Wextra -Werror -O2

all: sensor_node

sensor_node: sensor_node.c
	$(CC) $(CFLAGS) -DFW_VERSION=\"$(FW_VERSION)\" -o sensor_node sensor_node.c

clean:
	rm -f sensor_node

.PHONY: all clean
