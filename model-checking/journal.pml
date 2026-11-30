#define DRAFT 0
#define SUBMITTED 1
#define GRADED 2

byte state = DRAFT;
bool submitted_once = false;
bool graded_once = false;

active proctype Student() {
    atomic {
        state == DRAFT ->
        state = SUBMITTED;
        submitted_once = true
    }
}

active proctype Reviewer() {
    atomic {
#ifdef BROKEN
        (state == SUBMITTED || state == DRAFT) ->
#else
        state == SUBMITTED ->
#endif
        state = GRADED;
        graded_once = true
    }
}

ltl order { [] (graded_once -> submitted_once) }
ltl progress { [] (submitted_once -> <> graded_once) }
