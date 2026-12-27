#include <windows.h>
#include <stdio.h>
#include "game_html.h"
int WINAPI WinMain(HINSTANCE h,HINSTANCE p,LPSTR c,int s){
 char tmp[MAX_PATH], path[MAX_PATH];
 GetTempPathA(MAX_PATH,tmp);
 snprintf(path,MAX_PATH,"%sStrikeArena2.html",tmp);
 FILE*f=fopen(path,"wb"); if(!f) return 1;
 fwrite(game_html,1,game_html_len,f); fclose(f);
 ShellExecuteA(NULL,"open",path,NULL,NULL,SW_SHOWNORMAL);
 return 0;
}
