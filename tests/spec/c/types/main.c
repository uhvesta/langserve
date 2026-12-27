#define MAX_SLOTS 4

enum Kind {
    KIND_A = 0,
    KIND_B = 1,
    KIND_COUNT = 2
};

typedef int (transform_fn)(int x);

typedef struct {
    int id;
    const char * const *argv;
    int (*callback)(const void *ctx, int code);
    transform_fn *apply;
    int slots[MAX_SLOTS];
    double buckets[KIND_COUNT];
} Entry;

static int identity(int x) {
    return x;
}

static int on_event(const void *ctx, int code) {
    (void)ctx;
    return code;
}

int inspect_entry(const Entry *e) {
    int a = e->id;
    //         ^ type: int
    //         ^ def: 12
    const char * const *p = e->argv;
    //                  ^ type: char * const *
    //                         ^ type: char **
    //                         ^ def: 13
    int r = e->callback(e, 1);
    //         ^ type: int (*)(void *, int)
    //         ^ def: 14
    int s = e->apply(a);
    //         ^ type: int (*)(int)
    //         ^ def: 15
    int slot0 = e->slots[0];
    //             ^ type: int[4]
    //             ^ def: 16
    double b0 = e->buckets[KIND_A];
    //             ^ type: double[KIND_COUNT]
    //             ^ def: 17
    //                     ^ type: Kind
    //                     ^ def: 4
    (void)p;
    (void)slot0;
    (void)b0;
    return r + s;
}

void setup(void) {
    const char *items[1] = { "ok" };
    int dim = MAX_SLOTS;
    //        ^ type: int
    //        ^ def: 1
    (void)dim;
    Entry e = { 7, items, on_event, identity, { 1, 2, 3, 4 }, { 0.5, 1.5 } };
    // ^ def: 18
    //                    ^ def: 24
    //                              ^ def: 20
    inspect_entry(&e);
    // ^ def: 29
}
