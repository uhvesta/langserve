@interface Info {
    String name();
    int count() default 0;
}

@Info(name = "a", count = 2)
    //^ def: 2
                //^ def: 3
class Main {}
