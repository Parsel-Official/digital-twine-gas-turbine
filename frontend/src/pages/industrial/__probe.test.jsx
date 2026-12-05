import React from 'react';
import { screen, fireEvent, act } from '@testing-library/react';
import PDMPage from './PDMPage';
import { renderWithProviders } from '../../test-utils';

test('probe S1 recommendation strings', () => {
  jest.useFakeTimers();
  renderWithProviders(<PDMPage />);
  const combos = screen.getAllByRole('combobox');
  fireEvent.mouseDown(combos[0]);
  const option = screen.getAllByRole('option').find(o => o.textContent.includes('Sensor_1'));
  fireEvent.mouseDown(option);
  fireEvent.click(option);
  fireEvent.click(screen.getByRole('switch'));
  act(() => { jest.advanceTimersByTime(5100); });
  const recs = screen.queryAllByRole('listitem').map(e => e.textContent.slice(0, 60));
  console.log('RECS:', JSON.stringify(recs));
  jest.useRealTimers();
});

test('probe OFF crash', () => {
  jest.useFakeTimers();
  renderWithProviders(<PDMPage />);
  fireEvent.click(screen.getByRole('switch'));
  act(() => { jest.advanceTimersByTime(5100); });
  const lenBefore = document.body.textContent.length;
  fireEvent.click(screen.getByRole('switch'));
  act(() => { jest.advanceTimersByTime(100); });
  console.log('BODY LEN before/after:', lenBefore, document.body.textContent.length);
  console.log('HAS_RUN:', document.body.textContent.includes('RUN ANALYSIS'));
  jest.useRealTimers();
});
