#pragma once
extern int ctrl_record,ctrl_slot;
extern unsigned ctrl_ms;
void ctrl_init(int argc,char **argv);
void ctrl_wait(unsigned t);
void ctrl_step(void);
void ctrl_video(SDL_Surface *s);
void ctrl_note(const char *event,int a,int b,int c);
void ctrl_trigger(int script,int who);
void ctrl_opcode(int script,int who,int code,int arg);
int ctrl_yes(void);
void ctrl_buy(int store);
void ctrl_sell(void);
WORD ctrl_item(int flags);
WORD ctrl_subject(void);
void ctrl_equip(WORD item);
void ctrl_battle(int team,int boss);
int ctrl_move(void);
void ctrl_finish(void);
#define SDL_GetTicks() (ctrl_ms)
#define SDL_GetPerformanceCounter() ((uint64_t)ctrl_ms)
#define SDL_GetPerformanceFrequency() (1000ULL)
#define SDL_Delay(t) ctrl_wait((t))
