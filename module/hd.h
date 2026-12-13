/* hd.h: the HD texture switch (hd.c) */
#pragma once

/* 1 while an HD texture mod is installed (checked once, at the first use) */
int hd_on(void);
/* 1 if app:/... path names a file */
int hd_file(const char *path);
