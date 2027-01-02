/*
 * Plant supervisor program for OpenPLC Runtime v4.
 * Written in C against the runtime's program interface, so it builds on the
 * PLC without the OpenPLC Editor.
 *
 * Inputs (%IW0-3), read from the process simulator: level, pump, setpoint, inlet.
 * Outputs (%QW0-7), served as Modbus holding registers 0-7:
 *   0-3 copies of the inputs
 *   4   high level alarm (level >= 80)
 *   5   low level alarm (level <= 20)
 *   6   setpoint outside the normal band 40-60
 *   7   heartbeat, counts seconds
 */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define INPUTS 4
#define OUTPUTS 8

unsigned long long common_ticktime__ = 1000000000ULL;
char plc_program_md5[] = "6d656f77706c616e7473757065727631";

static uint16_t in[INPUTS];
static uint16_t out[OUTPUTS];
static uint16_t **in_table;
static uint16_t **out_table;

void setBufferPointers(void *ib, void *ob, void *iy, void *oy, uint16_t **iw, uint16_t **ow,
                       void *id, void *od, void *il, void *ol, void *mw, void *md, void *ml)
{
    in_table = iw;
    out_table = ow;
}

void glueVars(void)
{
    for (int i = 0; i < INPUTS; i++) in_table[i] = &in[i];
    for (int i = 0; i < OUTPUTS; i++) out_table[i] = &out[i];
}

void config_init__(void)
{
    for (int i = 0; i < OUTPUTS; i++) out[i] = 0;
}

void updateTime(void) {}

void config_run__(unsigned long tick)
{
    (void)tick;
    for (int i = 0; i < INPUTS; i++) out[i] = in[i];
    /* All zeros means the simulator has not answered yet. */
    bool live = in[0] || in[1] || in[2] || in[3];
    out[4] = live && in[0] >= 80;
    out[5] = live && in[0] <= 20;
    out[6] = live && (in[2] < 40 || in[2] > 60);
    out[7] = (uint16_t)(out[7] + 1);
}

void set_endianness(uint8_t value) { (void)value; }
uint16_t get_var_count(void) { return OUTPUTS; }
size_t get_var_size(size_t idx) { return idx < OUTPUTS ? sizeof(uint16_t) : 0; }
void *get_var_addr(size_t idx) { return idx < OUTPUTS ? &out[idx] : NULL; }
void set_trace(size_t idx, bool forced, void *val) { (void)idx; (void)forced; (void)val; }
