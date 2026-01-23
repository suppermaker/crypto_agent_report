from langgraph.types import interrupt, StateUpdate


def human_in_the_loop_node(state) -> StateUpdate:
    answer = interrupt(
        # This value will be sent to the client
        # as part of the interrupt information.
        ""
    )
    print(f"> Received an input from the interrupt: {answer}")
    return {"messages": answer}
