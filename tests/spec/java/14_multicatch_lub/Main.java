class Main {
    String f() {
        try {
            return "ok";
        } catch (IllegalArgumentException | NullPointerException e) {
            return e.getMessage();
                 //^ type: RuntimeException
        }
    }
}
