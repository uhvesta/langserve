#import "Box.h"

@implementation Box

@synthesize capacity = _capacity;
@synthesize label = _customLabel;

+ (instancetype)boxWithCapacity:(int)cap {
    Box *b = [[Box alloc] init];
    if (b) {
        [b setCapacity:cap];
    }
    return b;
}

- (BOOL)isEmpty {
    return _capacity == 0 ? YES : NO;
}

- (int)serializedSize {
    return _capacity;
}

- (BOOL)addWeight:(int)w error:(NSError **)error {
    if (w < 0) {
        if (error) {
            *error = nil;
        }
        return NO;
    }
    _capacity += w;
    return YES;
}

- (int)computeWithBlock:(int (^)(int x))fn {
    int (^doubleIt)(int) = ^int(int v) {
        return v * 2;
    };
    return fn(doubleIt(_capacity));
}

- (void)throwIfInvalid:(BOOL)bad {
    if (bad) {
        @throw [NSObject new];
    }
}

@end

@implementation Box (Helpers)

- (void)reset {
    [self setCapacity:0];
}

@end
