load("@bazel_skylib//lib:unittest.bzl", "analysistest")
load("@rules_testing//lib:analysis_test.bzl", "analysis_test")
load("@rules_testing//lib:test_suite.bzl", "test_suite")
load("@rules_testing//lib:util.bzl", "util")

Info = provider(fields = ["x"])

def _r(ctx):
    return [Info(x = 1)]

r = rule(_r)

def _sad(ctx):
    fail("meant to fail")

sad = rule(_sad)

def _one(name):
    util.helper_target(r, name = name + "_r")
    analysis_test(name = name, impl = _one_impl, targets = {"f": ":f", "r": name + "_r"})

def _one_impl(env, targets):
    env.expect.that_int(targets.r[Info].x).equals(1)
    files = targets.f[DefaultInfo].files.to_list()
    files[1].path  # ERROR there is one file

def _two(name):
    util.helper_target(sad, name = name + "_sad")
    analysis_test(name = name, impl = _two_impl, target = name + "_sad", expect_failure = True)

def _two_impl(env, target):
    env.expect.that_target(target).failures().contains_predicate(None)

def suite(name):
    test_suite(name = name, tests = [_one, _two])

def _t(ctx):
    env = analysistest.begin(ctx)
    target = analysistest.target_under_test(env)
    if target[Info].x != 1:
        analysistest.fail(env, "x")
    target[None]  # ERROR no provider
    return analysistest.end(env)

t_test = analysistest.make(_t)
