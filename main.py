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
        if isinstance(result, list) and len(result) > 0:
            last_message = result[-1]
            if 'content' in last_message:
                print(last_message['content'])
            else:
                print(str(last_message))
        else:
            print(result)
        print("="*80 + "\n")
    else:
        # Run in continuous loop
        try:
            run_agent_loop()
        except SystemExit:
            # Handle the sys.exit() call from our new tool
            print("Скрипт завершен по команде агента.")
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()