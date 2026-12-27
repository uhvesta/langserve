#pragma once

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

@protocol BoxSerializable
- (int)serializedSize;
@end

@interface Box : NSObject <BoxSerializable> {
    int _capacity;
    NSString *_customLabel;
}
@property (nonatomic, assign) int capacity;
@property (nonatomic, readonly, getter=isEmpty) BOOL empty;
@property (nonatomic, copy) NSString *label;

+ (instancetype)boxWithCapacity:(int)cap;
- (BOOL)addWeight:(int)w error:(NSError **)error;
- (int)computeWithBlock:(int (^)(int x))fn;
- (void)throwIfInvalid:(BOOL)bad;
@end

@interface Box (Helpers)
- (void)reset;
@end
