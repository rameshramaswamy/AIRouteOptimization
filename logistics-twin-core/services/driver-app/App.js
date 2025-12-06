import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import DriverHome from './src/screens/DriverHome';

export default function App() {
  return (
    <View style={styles.container}>
      <DriverHome />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#fff' },
});
