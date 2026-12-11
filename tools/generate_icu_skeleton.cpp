#include <unicode/uspoof.h>
#include <unicode/uchar.h>
#include <unicode/utf8.h>
#include <cstdio>
int main(){UErrorCode e=U_ZERO_ERROR;auto *s=uspoof_open(&e);if(U_FAILURE(e))return 1;for(int c=0;c<=0x10ffff;c++){if(!u_isdefined(c)||(c>=0xd800&&c<=0xdfff))continue;char in[8],out[256];int32_t n=0;U8_APPEND_UNSAFE(in,n,c);e=U_ZERO_ERROR;int len=uspoof_getSkeletonUTF8(s,0,in,n,out,sizeof(out),&e);if(U_FAILURE(e))return 2;if(n==len&&!__builtin_memcmp(in,out,n))continue;printf("%X;",c);for(int i=0;i<len;){int32_t cp;U8_NEXT(out,i,len,cp);printf("%X ",cp);}puts("");}uspoof_close(s);}
