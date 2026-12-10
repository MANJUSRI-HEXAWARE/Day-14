import csv
import heapq
from dataclasses import dataclass
from functools import total_ordering
from pathlib import Path


@total_ordering
@dataclass(eq=False)
class Learner:
    learner_id: str
    name: str
    course: str
    seniority: int
    registered_at: str
    score: int
    completed: frozenset

    def sort_key(self):
        return (self.course, -self.score, self.name)

    def __eq__(self, other):
        if not isinstance(other, Learner):
            return NotImplemented
        return self.sort_key() == other.sort_key()

    def __lt__(self, other):
        if not isinstance(other, Learner):
            return NotImplemented
        return self.sort_key() < other.sort_key()


def load_data():
    path = Path(__file__).with_name('sample_data.csv')
    with path.open(newline='', encoding='utf-8') as file:
        return [Learner(r['learner_id'], r['name'], r['course'],
                        int(r['seniority']), r['registered_at'],
                        int(r['score']), frozenset(filter(None, r['completed'].split(';'))))
                for r in csv.DictReader(file)]


def remove_duplicates(learners):
    seen = set()
    unique = []
    for learner in sorted(learners, key=lambda x: x.registered_at):
        key = (learner.learner_id, learner.course)
        if key not in seen:
            seen.add(key)
            unique.append(learner)
    return unique


def eligible(learner, prerequisites):
    return prerequisites[learner.course].issubset(learner.completed)


def promote(learners, seats, prerequisites):
    queues = {course: [] for course in seats}
    for i, learner in enumerate(learners):
        if eligible(learner, prerequisites):
            heapq.heappush(queues[learner.course],
                           (-learner.seniority, learner.registered_at, i, learner))
    roster = []
    for course, queue in queues.items():
        print(f'{course}: {seats[course]} available seats')
        for _ in range(min(seats[course], len(queue))):
            learner = heapq.heappop(queue)[3]
            roster.append(learner)
            print(f'  Promoted: {learner.name} | seniority={learner.seniority} | {learner.registered_at}')
        print('  Remaining waitlist:', ', '.join(item[3].name for item in sorted(queue)) or 'None')
    return roster


def batches(learners, size):
    if size <= 0:
        raise ValueError('Batch size must be positive')
    for i in range(0, len(learners), size):
        yield learners[i:i + size]


def main():
    learners = load_data()
    seats = {'Python': 3, 'Data Science': 3}
    prerequisites = {'Python': frozenset({'Basics'}),
                     'Data Science': frozenset({'Python', 'Statistics'})}
    # Clean registrations and check prerequisites before allocating seats.
    unique = remove_duplicates(learners)
    print('TASK 1 - Priority waitlist (eligible, unique registrations)')
    roster = promote(unique, seats, prerequisites)
    print('\nTASK 2 - Duplicate removal')
    print('Original:', len(learners), '| Unique:', len(unique), '| Removed:', len(learners)-len(unique))
    print('\nTASK 3 - Sorting final roster')
    by_key = sorted(roster, key=lambda x: (x.course, -x.score, x.name))
    by_comparison = sorted(roster)
    for label, result in [('Key function', by_key), ('total_ordering', by_comparison)]:
        print(label)
        for learner in result:
            print(f'  {learner.course} | {learner.score} | {learner.name}')
    print('Same order:', [x.learner_id for x in by_key] == [x.learner_id for x in by_comparison])
    print('\nTASK 4 - Generator batches')
    for i, batch in enumerate(batches(by_key, 2), 1):
        print(f'Batch {i}:', ', '.join(x.name for x in batch))
    print('\nTASK 5 - Prerequisite eligibility')
    for learner in unique:
        missing = prerequisites[learner.course] - learner.completed
        print(f'{learner.name} ({learner.course}):', 'Eligible' if not missing else 'Not eligible; missing ' + ', '.join(sorted(missing)))


if __name__ == '__main__':
    main()
