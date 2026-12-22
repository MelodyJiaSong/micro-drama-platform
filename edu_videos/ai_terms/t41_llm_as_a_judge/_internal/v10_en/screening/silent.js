function captionClock(){
 let time=0,playing=false,rate=1,epoch=performance.now()
 function sync(){let now=performance.now();if(playing)time=Math.min(D,time+(now-epoch)*rate/1000);epoch=now;if(time>=D)playing=false}
 return {get duration(){return D},get currentTime(){sync();return time},set currentTime(x){time=x;epoch=performance.now()},get paused(){return !playing},get ended(){return time>=D},get readyState(){return 4},set playbackRate(x){sync();rate=x},addEventListener(){},play(){epoch=performance.now();playing=true;draw(time);return Promise.resolve()},pause(){sync();playing=false;draw(time)}}
}
