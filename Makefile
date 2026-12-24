TARGET = MWVIEW
OBJS = main.o
CFLAGS = -O2 -G0 -Wall
CXXFLAGS = $(CFLAGS) -fno-exceptions -fno-rtti
ASFLAGS = $(CFLAGS)
LIBS = -lpspgum -lpspgu -lpsppower -lm
EXTRA_TARGETS = EBOOT.PBP
PSP_EBOOT_TITLE = MW Viewer
PSPSDK = $(shell psp-config --pspsdk-path)
PSP_LARGE_MEMORY = 1
include $(PSPSDK)/lib/build.mak

MKSFO = mksfoex -d MEMSIZE=1
