#include "common.h"
#include "adplug/emuopls.h"
#include "adplug/rix.h"
#include <cstdio>
#include <string>
int main(int argc,char** argv) {
  if(argc<3)return 2;
  const int rate=44100;
  auto op=CEmuopl::CreateEmuopl(OPLCORE::DBINT,Copl::TYPE_OPL2,rate);
  if(!op)return 3;
  CProvider_Filesystem pro;
  CrixPlayer player(op);
  if(!player.load("../mus.mkf",pro))return 4;
  int n=atoi(argv[1]);
  player.rewind(n);
  FILE *f=fopen(argv[2],"wb");
  if(!f)return 5;
  short buf[rate/70];int ticks=0;
  while(player.update() && ticks<42000) {
    op->update(buf,rate/70);
    fwrite(buf,2,rate/70,f);++ticks;
  }
  fclose(f);delete op;
  return ticks==42000?6:0;
}
