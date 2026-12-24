/* LD_PRELOAD constructor: dump mapped image of execute-only /utumno/utumno0.
 * Run as utumno0: gcc -m32 -shared -fPIC dump_utumno0.c -o dump0pre.so
 * LD_PRELOAD=/tmp/dump0pre.so /utumno/utumno0 >/dev/null
 * then inspect /tmp/ut0_dump.bin (only public wargame authorized).
 */
#include <fcntl.h>
#include <unistd.h>

__attribute__((constructor)) static void ctor(void) {
    int out = open("/tmp/ut0_dump.bin", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (out >= 0) {
        unsigned int addr = 0x08048000;
        unsigned int size = 0x4000;
        write(out, (void *)addr, size);
        close(out);
    }
}
