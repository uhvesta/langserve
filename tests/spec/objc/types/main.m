#if __has_include(<Foundation/Foundation.h>)
#import <Foundation/Foundation.h>
#else
#include <stddef.h>
typedef signed char BOOL;
#define YES ((BOOL)1)
#define NO ((BOOL)0)
#ifndef nil
#define nil ((id)0)
#endif

@interface NSObject
+ (instancetype)alloc;
+ (instancetype)new;
- (instancetype)init;
@end

@interface NSString : NSObject
- (unsigned long)length;
@end

@interface NSError : NSObject
@end
#endif

@protocol Measurable
- (int)measure;
@end

@interface Widget : NSObject <Measurable> {
    int _count;
    NSString *_title;
}
@property (nonatomic, assign) int count;
@property (nonatomic, copy) NSString *title;

- (BOOL)loadWithError:(NSError **)err;
//      ^ type: NSError (declared) via NSError** parameter
//      ^ def: 37
@end

@interface Widget (Extras)
- (void)reset;
@end

@implementation Widget
@synthesize count = _count;
@synthesize title = _title;

- (int)measure {
    return _count;
}

- (BOOL)loadWithError:(NSError **)err {
    if (_count < 0) {
        if (err) {
            *err = nil;
        }
        return NO;
    }
    return YES;
}
@end

@implementation Widget (Extras)
- (void)reset {
    self.count = 0;
    //   ^ type: int count
    //   ^ def: 34
}
@end

int run_widget(Widget *w) {
    //         ^ def: 30
    //                 ^ type: Widget *
    NSError *err = nil;
    int c = w.count;
    //        ^ type: int count
    //        ^ def: 34
    NSString *t = w.title;
    //        ^ type: NSString *
    //              ^ type: NSString *title
    //              ^ def: 35
    int m = [w measure];
    BOOL ok = [w loadWithError:&err];
    //   ^ type: BOOL
    //                          ^ type: NSError *
    [w reset];
    (void)t;
    return ok ? c + m : -1;
}
