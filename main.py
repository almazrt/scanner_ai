"""Main entry point for the scanner agent."""
import sys
from agent import create_agent_executor, process_next_file, run_agent_loop


def main():
    """Main function to run the agent."""
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        # Process a single file
        agent = create_agent_executor()
        result = process_next_file(agent)
        print("\n" + "="*80)
        print("Результат обработки:")
        # Extract messages from result
        if "messages" in result:
            last_message = result["messages"][-1]
            if hasattr(last_message, "content"):
                print(last_message.content)
            else:
                print(str(last_message))
        else:
            print(result)
        print("="*80 + "\n")
    else:
        # Run in continuous loop
        run_agent_loop()


if __name__ == "__main__":
    main()
