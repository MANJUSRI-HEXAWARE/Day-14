from dataclasses import dataclass
from datetime import datetime
from operator import attrgetter
from collections import Counter, defaultdict
import csv
import heapq
from pathlib import Path


@dataclass
class Ticket:
    ticket_number: int
    user: str
    summary: str
    priority: int
    created_time: datetime
    category: str
    status: str


def load_tickets(filename):
    tickets = []
    with open(filename, newline='', encoding='utf-8') as file:
        for row in csv.DictReader(file):
            tickets.append(Ticket(int(row['ticket_number']), row['user'],
                                  row['summary'], int(row['priority']),
                                  datetime.fromisoformat(row['created_time']),
                                  row['category'], row['status']))
    return tickets


# Task 1: Keep the earliest ticket for each (user, summary).
def remove_duplicates(tickets):
    seen = set()
    unique = []
    for ticket in sorted(tickets, key=attrgetter('created_time', 'ticket_number')):
        key = (ticket.user, ticket.summary)
        if key not in seen:
            seen.add(key)
            unique.append(ticket)
    return unique


# Task 2: Higher priority first; earlier time and smaller number break ties.
def ticket_key(ticket):
    return (-ticket.priority, ticket.created_time, ticket.ticket_number)


def sort_tickets(tickets):
    # Stable sorting: secondary keys first, primary key last.
    ordered = sorted(tickets, key=attrgetter('created_time', 'ticket_number'))
    return sorted(ordered, key=lambda ticket: -ticket.priority)


# Task 3: Python's min-heap uses negative priority for highest-first service.
def process_queue(tickets):
    queue = []
    for index, ticket in enumerate(tickets):
        heapq.heappush(queue, (*ticket_key(ticket), index, ticket))
    served = []
    while queue:
        served.append(heapq.heappop(queue)[-1])
    return served


# Task 4: Count tickets by category and by user.
def ticket_report(tickets):
    categories = Counter(ticket.category for ticket in tickets)
    users = defaultdict(int)
    for ticket in tickets:
        users[ticket.user] += 1
    return categories, users


# Task 5: Custom iterator that skips resolved tickets.
class UnresolvedTicketIterator:
    def __init__(self, tickets):
        self.tickets = tickets
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        while self.index < len(self.tickets):
            ticket = self.tickets[self.index]
            self.index += 1
            if ticket.status.strip().lower() != 'resolved':
                return ticket
        raise StopIteration


def show_tickets(tickets):
    print(f"{'ID':<5} {'User':<10} {'Priority':<9} {'Created time':<20} {'Category':<12} {'Status':<12} Summary")
    print('-' * 105)
    for t in tickets:
        print(f'{t.ticket_number:<5} {t.user:<10} {t.priority:<9} {str(t.created_time):<20} {t.category:<12} {t.status:<12} {t.summary}')


def main():
    tickets = load_tickets(Path(__file__).with_name('tickets.csv'))
    print('SUPPORT TICKET QUEUE')
    print(f'Input tickets: {len(tickets)}')
    show_tickets(tickets)
    unique = remove_duplicates(tickets)
    print('\nTASK 1 - REMOVE DUPLICATES')
    print('Removed ticket numbers:', sorted({t.ticket_number for t in tickets} - {t.ticket_number for t in unique}))
    print('Remaining tickets:', len(unique))
    show_tickets(unique)
    print('\nTASK 2 - SORT TICKETS')
    ordered = sort_tickets(unique)
    show_tickets(ordered)
    print('\nTASK 3 - PRIORITY QUEUE SERVICE ORDER')
    served = process_queue(unique)
    show_tickets(served)
    print('\nTASK 4 - CATEGORY AND USER REPORT')
    categories, users = ticket_report(unique)
    print('Tickets per category:')
    for name, count in sorted(categories.items()):
        print(f'{name}: {count}')
    print('Tickets per user:')
    for name, count in sorted(users.items()):
        print(f'{name}: {count}')
    print('\nTASK 5 - UNRESOLVED TICKETS')
    unresolved = list(UnresolvedTicketIterator(ordered))
    show_tickets(unresolved)
    print('Total unresolved:', len(unresolved))


if __name__ == '__main__':
    main()
