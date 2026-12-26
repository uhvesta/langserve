package app;

import lombok.Builder;
import lombok.Data;
import lombok.RequiredArgsConstructor;
import lombok.Value;
import lombok.With;
import lombok.extern.slf4j.Slf4j;

@Data
class User {
    private String name;
    private boolean active;
    private final int id;
}

@Value
@With
@Builder
class Point {
    int x;
    int y;
    final String label;
}

@RequiredArgsConstructor
class Service {
    private final String url;
}

@Slf4j
class Main {
    void use(User u, Point p) {
        String s = u.getName();
        boolean b = u.isActive();
        int i = u.getId();
        u.setName("alice");
        u.setActive(true);
        Point p2 = p.withX(10);
        Object bp = Point.builder();
        Object lg = log;
        u.noSuchMethod(); // ERROR cannot find method
    }
}
