"use client";

import React, { useEffect, useState } from "react";
import { MapContainer, TileLayer, Rectangle, useMap } from "react-leaflet";
import "leaflet/dist/leaflet.css";

interface MapProps {
  bbox: number[] | null;
}

// Helper component to auto-zoom the map when a new bounding box is generated
function MapUpdater({ bounds }: { bounds: [[number, number], [number, number]] | null }) {
  const map = useMap();
  useEffect(() => {
    if (bounds) {
      map.fitBounds(bounds, { padding: [20, 20] });
    }
  }, [bounds, map]);
  return null;
}

export default function Map({ bbox }: MapProps) {
  // HYDRATION LOCK: Prevents Leaflet from crashing during Next.js SSR
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  if (!isMounted) {
    return null; // Return nothing while React hydrates on the server
  }

  // Convert STAC Bounding Box [min_lon, min_lat, max_lon, max_lat]
  // to Leaflet Bounds [[min_lat, min_lon], [max_lat, max_lon]]
  const bounds: [[number, number], [number, number]] | null =
    bbox && bbox.length === 4
      ? [
          [bbox[1], bbox[0]],
          [bbox[3], bbox[2]],
        ]
      : null;

  const defaultCenter: [number, number] = [27.7172, 85.324]; // Kathmandu default

  return (
    <MapContainer
      center={defaultCenter}
      zoom={11}
      style={{ height: "100%", width: "100%", background: "#0b0f19", zIndex: 0 }}
    >
      <TileLayer
        attribution='&copy; <a href="https://carto.com/">CARTO</a>'
        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
      />
      {bounds && (
        <>
          <Rectangle
            bounds={bounds}
            pathOptions={{
              color: "#06b6d4",
              weight: 2,
              fillColor: "#06b6d4",
              fillOpacity: 0.15,
              dashArray: "4 4",
            }}
          />
          <MapUpdater bounds={bounds} />
        </>
      )}
    </MapContainer>
  );
}