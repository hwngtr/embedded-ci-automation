CC ?= gcc
CFLAGS ?= -Wall -Wextra -O2

all: sensor_node

sensor_node: sensor_node.c
	$(CC) $(CFLAGS) -o sensor_node sensor_node.c

clean:
	rm -f sensor_node

.PHONY: all clean
