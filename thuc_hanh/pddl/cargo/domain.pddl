(define (domain air-cargo)
    (:requirements: trips)
    (:predicates (In ?obj ?place) (At ?obj ?place) (Plane ?obj) (Cargo ?obj) (Airport ?obj) )
    (
        action: LOAD
            :parameters()
    )
)
