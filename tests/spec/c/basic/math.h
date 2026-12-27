#pragma once
#ifndef Z_MATH_H
#define Z_MATH_H

typedef unsigned int uInt;
typedef unsigned long uLong;

#define DOUBLE(x) ((x) + (x))
#define Z_MAX 1024

struct Point {
    int x;
    int y;
};

typedef struct Point Point;
typedef Point *PointPtr;

int point_sum(const Point *p);
uLong scale_val(uInt v, int factor);

#endif
