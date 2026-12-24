#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
const char CMD[] = "cat ~/ctf-lab/challenges/aslr-lab/flag.txt";
int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    char buf[128];
    printf("fmt> ");
    fgets(buf, sizeof(buf), stdin);
    printf(buf);
    printf("\npay> ");
    read(0, buf, 256);
    return 0;
}
