from azure.eventhub import (
    EventHubProducerClient,
    EventData
)

from app.core.config import settings


producer = EventHubProducerClient.from_connection_string(
    conn_str=settings.EVENT_HUB_CONNECTION_STRING,
    eventhub_name=settings.EVENT_HUB_NAME
)

with producer:
    batch = producer.create_batch()

    batch.add(
        EventData(
            '{"event_type":"TEST_EVENT","message":"Hello Azure Event Hubs"}'
        )
    )

    producer.send_batch(batch)

print("Test event published successfully!")