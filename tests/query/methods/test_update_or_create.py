from piccolo.columns.column_types import ForeignKey
from piccolo.testing.test_case import AsyncTableTest
from tests.base import DBTestCase
from tests.example_apps.music.tables import Band, Manager


class TestUpdateOrCreate(DBTestCase):
    def test_simple_where_clause_create(self):
        """
        Test `update_or_create` creates a new row when it doesn't exist.
        """
        # When the row doesn't exist in the db, it should be created:
        instance = Band.objects().update_or_create(
            Band.name == "Pink Floyd",
            defaults={Band.popularity: 100},
        ).run_sync()

        self.assertIsInstance(instance, Band)
        self.assertEqual(instance.name, "Pink Floyd")
        self.assertEqual(instance.popularity, 100)
        self.assertEqual(instance._was_created, True)

        # Verify it's in the database
        db_instance = (
            Band.objects().where(Band.name == "Pink Floyd").first().run_sync()
        )
        assert db_instance is not None
        self.assertEqual(db_instance.popularity, 100)

    def test_simple_where_clause_update(self):
        """
        Test `update_or_create` updates an existing row.
        """
        # Create initial row
        self.insert_row()

        # When the row already exists in the db, it should be updated:
        instance = Band.objects().update_or_create(
            Band.name == "Pythonistas",
            defaults={Band.popularity: 5000},
        ).run_sync()

        self.assertIsInstance(instance, Band)
        self.assertEqual(instance.name, "Pythonistas")
        self.assertEqual(instance.popularity, 5000)
        self.assertEqual(instance._was_created, False)

        # Verify the update persisted to the database
        db_instance = (
            Band.objects().where(Band.name == "Pythonistas").first().run_sync()
        )
        assert db_instance is not None
        self.assertEqual(db_instance.popularity, 5000)

    def test_complex_where_clause_create(self):
        """
        Test `update_or_create` with complex where clauses for creation.
        """
        self.insert_rows()

        # When the row doesn't exist in the db:
        instance = (
            Band.objects()
            .update_or_create(
                (Band.name == "New Band") & (Band.popularity == 2000),
                defaults={},
            )
            .run_sync()
        )
        self.assertIsInstance(instance, Band)
        self.assertEqual(instance.name, "New Band")
        self.assertEqual(instance.popularity, 2000)
        self.assertEqual(instance._was_created, True)

    def test_complex_where_clause_update(self):
        """
        Test `update_or_create` with complex where clauses for updates.
        """
        self.insert_rows()

        # When the row already exists in the db:
        instance = (
            Band.objects()
            .update_or_create(
                (Band.name == "Pythonistas") & (Band.popularity == 1000),
                defaults={Band.popularity: 3000},
            )
            .run_sync()
        )
        self.assertIsInstance(instance, Band)
        self.assertEqual(instance.name, "Pythonistas")
        self.assertEqual(instance.popularity, 3000)
        self.assertEqual(instance._was_created, False)

        # Verify the update persisted
        db_instance = (
            Band.objects().where(Band.name == "Pythonistas").first().run_sync()
        )
        assert db_instance is not None
        self.assertEqual(db_instance.popularity, 3000)

    def test_update_with_multiple_fields(self):
        """
        Test updating multiple fields at once.
        """
        # Create a manager first
        manager = Manager({Manager.name: "Guido"})
        manager.save().run_sync()

        # Create initial band
        Band({Band.name: "Test Band", Band.popularity: 100}).save().run_sync()

        # Update multiple fields
        instance = Band.objects().update_or_create(
            Band.name == "Test Band",
            defaults={Band.popularity: 5000, Band.manager: manager.id},
        ).run_sync()

        self.assertEqual(instance.name, "Test Band")
        self.assertEqual(instance.popularity, 5000)
        self.assertEqual(instance.manager, manager.id)
        self.assertEqual(instance._was_created, False)

    def test_prefetch_existing_object(self):
        """
        Test that `update_or_create` works with the `prefetch` clause
        for existing rows.
        """
        self.insert_rows()

        # With prefetch clause
        band = (
            Band.objects()
            .update_or_create(
                Band.name == "Pythonistas",
                defaults={Band.popularity: 9999},
            )
            .prefetch(Band.manager)
            .run_sync()
        )
        self.assertIsInstance(band.manager, Manager)  # type: ignore
        self.assertEqual(band.manager.name, "Guido")  # type: ignore
        self.assertEqual(band.popularity, 9999)
        self.assertEqual(band._was_created, False)

        # Just passing it straight into objects
        band = (
            Band.objects(Band.manager)
            .update_or_create(
                Band.name == "Pythonistas",
                defaults={Band.popularity: 8888},
            )
            .run_sync()
        )
        self.assertIsInstance(band.manager, Manager)
        self.assertEqual(band.popularity, 8888)

    def test_prefetch_new_object(self):
        """
        Test that `update_or_create` works with the `prefetch` clause
        for newly created rows.
        """
        manager = Manager({Manager.name: "Guido"})
        manager.save().run_sync()

        # With prefetch clause
        band = (
            Band.objects()
            .update_or_create(
                (Band.name == "New Band") & (Band.manager == manager),
                defaults={Band.popularity: 7777},
            )
            .prefetch(Band.manager)
            .run_sync()
        )
        self.assertIsInstance(band.manager, Manager)  # type: ignore
        self.assertEqual(band.name, "New Band")  # type: ignore
        self.assertEqual(band.popularity, 7777)
        self.assertEqual(band._was_created, True)

    def test_no_defaults(self):
        """
        Test `update_or_create` with no defaults specified.
        """
        # Create a row
        Band({Band.name: "Test Band", Band.popularity: 100}).save().run_sync()

        # Update with no defaults should still work (no-op update)
        instance = Band.objects().update_or_create(
            Band.name == "Test Band",
        ).run_sync()

        self.assertEqual(instance.name, "Test Band")
        self.assertEqual(instance.popularity, 100)
        self.assertEqual(instance._was_created, False)


class BandNotNull(Band, tablename="band_not_null"):
    manager = ForeignKey(Manager, null=False)


class TestUpdateOrCreateNotNull(AsyncTableTest):

    tables = [BandNotNull, Manager]

    async def test_not_null(self):
        """
        Test that `update_or_create` works with non-nullable foreign keys.
        """
        manager = Manager({Manager.name: "Test"})
        await manager.save()

        # Create
        instance = await BandNotNull.objects().update_or_create(
            BandNotNull.manager == manager,
            defaults={BandNotNull.popularity: 100},
        )
        self.assertIsInstance(instance, BandNotNull)
        self.assertEqual(instance._was_created, True)

        # Update
        instance = await BandNotNull.objects().update_or_create(
            BandNotNull.manager == manager,
            defaults={BandNotNull.popularity: 200},
        )
        self.assertIsInstance(instance, BandNotNull)
        self.assertEqual(instance.popularity, 200)
        self.assertEqual(instance._was_created, False)
