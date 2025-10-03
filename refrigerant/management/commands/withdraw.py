from django.core.management.base import BaseCommand
from ...models import Vessel
from django.db.models import F
import threading


class Command(BaseCommand):
    help = "Simulate condition when withdrawing refrigerant from a vessel."

    def handle(self, *args, **kwargs):
        vessel = Vessel.objects.create(name="Test Vessel", content=50)
        self.stdout.write("Simulating condition...")
        self.run_simulation(vessel.id)

    def run_simulation(self, vessel_id):
        barrier = threading.Barrier(2)

        def withdraw(amount: int):
            barrier.wait()
            updated = Vessel.objects.filter(
                id=vessel_id,
                content__gte=amount
            ).update(content=F("content") - amount)

            if not updated:
                self.stdout.write(f"Vessel bevat {Vessel.objects.get(id=vessel_id).content} kg, kan niet {amount} kg eruit halen.")
            

        t1 = threading.Thread(target=withdraw, kwargs={"amount": 10})
        t2 = threading.Thread(target=withdraw, kwargs={"amount": 10})
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        vessel = Vessel.objects.get(id=vessel_id)
        self.stdout.write(f"Remaining content: {vessel.content} kg")
